"""A curated vocabulary of concrete, checkable technical skills.

The guard only polices *named tools and technologies* — the class of claim that
an LLM most often fabricates when tailoring a resume ("added Kubernetes",
"proficient in Rust") and that a reader can verify against the source. Soft
claims ("strong communicator") are deliberately out of scope: they can't be
fact-checked mechanically, so the guard leaves them alone.

Extend `TECH_VOCAB` for your domain. Matching is case-insensitive and
word-boundary aware, so `Go` won't match inside `Google`.
"""

TECH_VOCAB: set[str] = {
    # languages
    "python", "javascript", "typescript", "java", "kotlin", "go", "golang",
    "rust", "ruby", "php", "c", "c++", "c#", "swift", "scala", "elixir", "sql",
    "bash", "r", "matlab", "vba",
    # frontend
    "react", "next.js", "nextjs", "vue", "angular", "svelte", "tailwind",
    "redux", "webpack", "vite",
    # backend / frameworks
    "node.js", "nodejs", "express", "fastapi", "flask", "django", "spring",
    "rails", "laravel", ".net", "graphql", "rest",
    # data / ml
    "pandas", "numpy", "scikit-learn", "sklearn", "pytorch", "tensorflow",
    "keras", "spark", "hadoop", "airflow", "dbt", "snowflake", "bigquery",
    # databases
    "postgresql", "postgres", "mysql", "mongodb", "redis", "elasticsearch",
    "cassandra", "dynamodb", "sqlite",
    # infra / devops
    "docker", "kubernetes", "k8s", "terraform", "ansible", "nginx", "traefik",
    "jenkins", "github actions", "gitlab ci", "circleci", "prometheus",
    "grafana", "kafka", "rabbitmq",
    # cloud
    "aws", "azure", "gcp", "google cloud", "lambda", "s3", "ec2", "cloudflare",
    # tooling
    "git", "linux", "graphql", "openapi", "swagger", "figma", "jira",
    "selenium", "playwright", "puppeteer", "pytest", "jest", "cypress",
    # automation / ai
    "n8n", "make", "zapier", "openai", "anthropic", "claude", "langchain",
    "llm", "rag", "embeddings",
}
