from core.browser import BrowserContext
from core.store import JobStore
from typing import List, Dict, Tuple
import re

class LinkedInEasyApply:
    def __init__(self, email: str, password: str, store: JobStore,
                 keywords: str, locations: List[str], seniority: List[str],
                 date_posted: str, cv_path: str, dry_run: bool,
                 headless: bool, rate_min: int, rate_max: int, apply_limit: int):
        self.email = email
        self.password = password
        self.store = store
        self.keywords = keywords
        self.locations = locations
        self.seniority = seniority
        self.date_posted = date_posted
        self.cv_path = cv_path
        self.dry_run = dry_run
        self.headless = headless
        self.rate_min = rate_min
        self.rate_max = rate_max
        self.apply_limit = apply_limit

    def login(self, page):
        page.goto("https://www.linkedin.com/login", timeout=60000)
        page.fill('input#username', self.email)
        page.fill('input#password', self.password)
        page.click('button[type="submit"]')
        page.wait_for_load_state("networkidle")
        # Si hay 2FA o captcha, el usuario debe completarlo manualmente.
        if "checkpoint" in page.url:
            page.pause()  # permite que el usuario complete el desafío manualmente

    def search_jobs(self, page, location: str):
        page.goto("https://www.linkedin.com/jobs/", timeout=60000)
        page.wait_for_selector('input[aria-label="Search by title, skill, or company"]')
        page.fill('input[aria-label="Search by title, skill, or company"]', self.keywords)
        page.fill('input[aria-label="City, state, or zip code"]', location)
        page.keyboard.press("Enter")
        page.wait_for_load_state("networkidle")

        # Filtros simples (fecha, nivel)
        page.get_by_role("button", name=re.compile("Date posted", re.I)).click()
        page.get_by_role("button", name=self.date_posted).click()
        page.get_by_role("button", name=re.compile("Show results", re.I)).click()

        try:
            page.get_by_role("button", name=re.compile("Experience level", re.I)).click()
            for lvl in self.seniority:
                with page.expect_navigation():
                    page.get_by_role("button", name=lvl).click()
            page.get_by_role("button", name=re.compile("Show results", re.I)).click()
        except Exception:
            pass

        page.wait_for_load_state("networkidle")

    def iterate_results(self, page) -> List[Dict]:
        items = []
        page.wait_for_selector('ul.jobs-search__results-list li', timeout=30000)
        cards = page.query_selector_all('ul.jobs-search__results-list li')
        for c in cards:
            link = c.query_selector('a[href*="/jobs/view/"]')
            if not link: 
                continue
            url = link.get_attribute("href")
            title = (c.query_selector('h3') or c).inner_text().strip()
            company = (c.query_selector('.job-card-container__primary-description') or c).inner_text().strip()
            loc = (c.query_selector('.job-card-container__metadata-item') or c).inner_text().strip()
            job_id_match = re.search(r'/jobs/view/(\d+)', url or "")
            job_id = job_id_match.group(1) if job_id_match else url
            items.append({"id": job_id, "title": title, "company": company, "location": loc, "url": url})
        return items

    def apply_easy(self, page, job) -> Tuple[bool, str]:
        page.goto(job["url"], timeout=60000)
        page.wait_for_load_state("networkidle")
        try:
            apply_btn = page.get_by_role("button", name=re.compile("Easy Apply|Aplicación sencilla|Solicitud sencilla", re.I))
            apply_btn.click()
        except Exception:
            return False, "No Easy Apply"

        # flujo de formulario simple, avanza páginas
        try:
            if self.cv_path:
                # Subir CV si lo permite
                file_inputs = page.query_selector_all('input[type="file"]')
                if file_inputs:
                    file_inputs[0].set_input_files(self.cv_path)

            # Avanzar
            for _ in range(5):
                next_btns = page.query_selector_all('button[aria-label*="Next"], button[aria-label*="Siguiente"], button[aria-label*="Review"]')
                if not next_btns:
                    break
                next_btns[0].click()
                page.wait_for_load_state("networkidle")

            # Enviar o revisar
            submit = page.query_selector('button[aria-label*="Submit"], button[aria-label*="Enviar solicitud"]')
            if submit:
                if self.dry_run:
                    # Cierra sin enviar
                    close = page.query_selector('button[aria-label*="Dismiss"], button[aria-label*="Cerrar"]')
                    if close:
                        close.click()
                    return True, "Dry-run OK"
                else:
                    submit.click()
                    page.wait_for_load_state("networkidle")
                    return True, "Applied"
        except Exception as e:
            return False, f"Error during apply: {e}"

        return False, "Flow not recognized"

    def run(self):
        from core.browser import BrowserContext
        applied = 0
        summary = {"processed": 0, "applied": 0, "skipped": 0, "errors": 0, "notes": []}
        with BrowserContext(headless=self.headless) as b:
            page = b.page
            self.login(page)
            for loc in self.locations:
                self.search_jobs(page, loc)
                jobs = self.iterate_results(page)
                for job in jobs:
                    summary["processed"] += 1
                    if self.store.already_applied("linkedin", job["id"]):
                        summary["skipped"] += 1
                        continue
                    ok, msg = self.apply_easy(page, job)
                    if ok:
                        status = "applied" if msg in ("Applied","Dry-run OK") else "skipped"
                        self.store.upsert_application("linkedin", job["id"], job["title"], job["company"], job["location"], job["url"], status, msg)
                        if msg == "Applied":
                            applied += 1
                            summary["applied"] += 1
                        else:
                            summary["notes"].append(f"{job['id']}: {msg}")
                    else:
                        summary["errors"] += 1
                        summary["notes"].append(f"{job['id']}: {msg}")
                    b.human_pause(self.rate_min, self.rate_max)
                    if applied >= self.apply_limit and not self.dry_run:
                        return True, summary
        return True, summary