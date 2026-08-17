"""
DevMatch — Job Helpers and Sanitization Utilities
Provee utilidades para filtrado de roles de software, limpieza de HTML,
extracción de salarios y normalización de textos.
"""
import html
import re
from typing import Any

# Palabras clave que identifican inequívocamente puestos que NO son de desarrollo de software
NON_TECH_ROLES = {
    "sales", "representative", "graphic", "designer", "marketing",
    "content reviewer", "office assistant", "deduplication", "account executive",
    "customer support", "recruiter", "hr ", "financial", "writer", "copywriter",
    "patient care", "service desk", "support jedi", "data labeling", "telemarketing",
    "media buyer", "social media", "call center", "accountant", "receptionist",
    "nurse", "driver", "chef", "waiter", "cashier", "legal counsel", "paralegal",
    "porter", "machinist", "cook", "warehouse", "mechanic", "carpenter", "cleaner",
    "electrician", "plumber", "security guard", "housekeeper", "hostess", "barista",
    "clerk", "bartender", "janitor", "dockworker", "flight attendant", "pilot"
}

# Palabras clave indispensables para un puesto técnico de software
TECH_ROLE_KEYWORDS = {
    "developer", "engineer", "frontend", "backend", "fullstack", "full-stack",
    "front-end", "back-end", "software", "programmer", "react", "python",
    "javascript", "typescript", "node", "fastapi", "devops", "cloud", "golang",
    "django", "vue", "angular", "c#", "dotnet", ".net", "java", "kotlin", "mobile",
    "ios", "android", "qa engineer", "sre", "data engineer", "machine learning", "ai engineer",
    "architect", "web developer", "systems engineer", "rust", "php", "laravel", "ruby", "rails"
}

# Palabras clave de seniority alto
SENIOR_KEYWORDS = {
    "senior", "lead", "principal", "staff", "architect",
    "director", "head of", "sr.", "sr ", "tier iii", "tier 3",
    "engineering manager", "team lead", "vp of", "vp "
}

# Palabras clave de seniority junior
JUNIOR_KEYWORDS = {
    "junior", "entry", "associate", "trainee", "intern", "internship", "jr", "jr.", "starter", "grad", "graduate"
}


def strip_html(raw_html: str | None) -> str:
    """Elimina etiquetas HTML y decodifica entidades."""
    if not raw_html:
        return ""
    clean = re.sub(r"<[^>]+>", " ", str(raw_html))
    clean = html.unescape(clean)
    return re.sub(r"\s+", " ", clean).strip()


def sanitize_query(query: str) -> str:
    """Limpia la query quitando paréntesis o caracteres especiales."""
    cleaned = re.sub(r"[^\w\s-]", " ", query)
    words = [w.strip() for w in cleaned.split() if len(w.strip()) > 1]
    return " ".join(words[:3])


def is_valid_software_job(title: str, description: str | None = None) -> bool:
    """Verifica que el título y la descripción correspondan a un trabajo de desarrollo de software."""
    t = title.lower()

    # 1. Descartar si el título contiene roles no técnicos o profesiones no software
    if any(non_tech in t for non_tech in NON_TECH_ROLES):
        return False

    # 2. Requerir que el título contenga al menos un término técnico
    if any(tech in t for tech in TECH_ROLE_KEYWORDS):
        return True

    # 3. Si en el título no es evidente, revisar la descripción si contiene keywords fuertes
    if description:
        d = description.lower()
        has_tech_in_desc = any(tech in d for tech in TECH_ROLE_KEYWORDS)
        # Asegurar que el título suene a tecnología (contiene 'tech', 'data', 'coder', 'web')
        if has_tech_in_desc and any(term in t for term in ["tech", "data", "web", "code", "dev", "app", "system"]):
            return True

    return False


def parse_salary_range(text: str | None) -> tuple[float | None, float | None, str | None]:
    """Extrae salarios mínimos, máximos y moneda de cadenas de texto."""
    if not text:
        return None, None, None

    currency = None
    if "$" in text or "USD" in text:
        currency = "USD"
    elif "€" in text or "EUR" in text:
        currency = "EUR"
    elif "£" in text or "GBP" in text:
        currency = "GBP"

    # Buscar patrones como $50,000 - $80,000 o 50k - 80k
    k_matches = re.findall(r"(\d+(?:\.\d+)?)\s*k", text, flags=re.IGNORECASE)
    if k_matches:
        vals = [float(v) * 1000 for v in k_matches]
        if len(vals) >= 2:
            return min(vals), max(vals), currency
        elif len(vals) == 1:
            return vals[0], None, currency

    nums = re.findall(r"\d+[\d,]*", text)
    if nums:
        clean_nums = []
        for n in nums:
            try:
                val = float(n.replace(",", ""))
                if val >= 1000:
                    clean_nums.append(val)
            except ValueError:
                continue
        if len(clean_nums) >= 2:
            return min(clean_nums), max(clean_nums), currency
        elif len(clean_nums) == 1:
            return clean_nums[0], None, currency

    return None, None, currency
