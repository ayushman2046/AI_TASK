# CI/CD Pipeline Setup

This project uses GitHub Actions for continuous integration and deployment.

## 🚀 Workflows

### 1. **CI - Tests and Linting** (`.github/workflows/ci.yml`)

Runs on every push and pull request to `main` and `develop` branches.

**What it does:**
- ✅ Tests on Python 3.9, 3.10, 3.11
- ✅ Spins up MongoDB for testing
- ✅ Runs linting (flake8, black)
- ✅ Runs unit tests with coverage
- ✅ Security scanning (safety, bandit)
- ✅ Verifies app can start

### 2. **CD - Deploy** (`.github/workflows/cd.yml`)

Runs on push to `main` or when creating version tags.

**What it does:**
- 🚀 Deploys to staging on `main` push
- 🚀 Deploys to production on version tags (v1.0.0)
- 📦 Creates GitHub releases
- 🔔 Sends deployment notifications

### 3. **PR Check** (`.github/workflows/pr-check.yml`)

Runs on every pull request.

**What it does:**
- ✅ Code formatting check
- ✅ Linting
- ✅ Quick test suite
- ✅ Checks for secrets in code
- ✅ PR size analysis
- 💬 Comments on PR with results

## 🔐 Required Secrets

Add these secrets in GitHub: **Settings → Secrets and variables → Actions**

### For CI/CD:
```
OPENAI_API_KEY          # Your OpenAI API key (for testing)
ANTHROPIC_API_KEY       # Your Anthropic API key (optional)
```

### For Deployment (choose your platform):

**SSH Deployment:**
```
STAGING_HOST            # Staging server hostname
STAGING_USERNAME        # SSH username
STAGING_SSH_KEY         # Private SSH key
PRODUCTION_HOST         # Production server hostname
PRODUCTION_USERNAME     # SSH username
PRODUCTION_SSH_KEY      # Private SSH key
```

**Heroku:**
```
HEROKU_API_KEY
HEROKU_EMAIL
```

**AWS:**
```
AWS_ACCESS_KEY_ID
AWS_SECRET_ACCESS_KEY
```

## 📋 Setup Instructions

### 1. Install Pre-commit Hook

```bash
cp scripts/pre-commit .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
```

This will run checks before each commit locally.

### 2. Add GitHub Secrets

1. Go to your repo: **Settings → Secrets and variables → Actions**
2. Click **New repository secret**
3. Add the required secrets

### 3. Configure Deployment

Edit `.github/workflows/cd.yml` and uncomment your deployment method:
- SSH
- Heroku
- AWS
- Docker

### 4. Create Branches

```bash
# Create develop branch
git checkout -b develop
git push origin develop

# Protect main branch
# Go to Settings → Branches → Add rule
# - Require pull request reviews
# - Require status checks to pass
```

## 🔄 Git Workflow

### Development Flow:

```bash
# 1. Create feature branch
git checkout -b feature/your-feature-name

# 2. Make changes and commit
git add .
git commit -m "feat: add new feature"

# 3. Push and create PR
git push origin feature/your-feature-name
```

### Pull Request Process:

1. **Create PR** to `develop` branch
2. **Automated checks** run (PR Check workflow)
3. **Code review** by team members
4. **Merge** to `develop`
5. **CI workflow** runs on `develop`

### Release Process:

```bash
# 1. Merge develop to main
git checkout main
git merge develop
git push origin main

# 2. Create version tag
git tag -a v1.0.0 -m "Release v1.0.0"
git push origin v1.0.0

# 3. CD workflow deploys to production
```

## 🧪 Running Tests Locally

```bash
# Install test dependencies
pip install pytest pytest-cov black flake8

# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=app --cov-report=html

# Check formatting
black --check app/

# Run linter
flake8 app/
```

## 📊 Monitoring CI/CD

### View Workflow Runs:
- Go to **Actions** tab in GitHub
- Click on a workflow to see details
- View logs for each job

### Badge Status:
Add to README.md:
```markdown
![CI](https://github.com/username/repo/workflows/CI/badge.svg)
![CD](https://github.com/username/repo/workflows/CD/badge.svg)
```

## 🛠️ Customization

### Modify Python Versions:
Edit `matrix.python-version` in `ci.yml`

### Change Test Database:
Edit MongoDB service in `ci.yml`

### Add More Checks:
Add steps to workflows in `.github/workflows/`

## 🐛 Troubleshooting

### Tests fail in CI but pass locally:
- Check MongoDB is running in CI
- Verify environment variables
- Check Python version compatibility

### Deployment fails:
- Verify secrets are set correctly
- Check server connectivity
- Review deployment logs

### Pre-commit hook blocks commits:
- Fix failing checks
- Or skip with: `git commit --no-verify` (not recommended)

## 📚 Resources

- [GitHub Actions Docs](https://docs.github.com/en/actions)
- [pytest Documentation](https://docs.pytest.org/)
- [Black Code Style](https://black.readthedocs.io/)
- [Flake8 Linting](https://flake8.pycqa.org/)

---

**Happy coding! 🚀**
