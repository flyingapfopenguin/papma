# Contributing to PAPMA

Thank you for your interest in contributing to PAPMA!
This document provides guidelines and instructions for contributing to the project.

## Getting Started

Before contributing, please follow the [Installation guide](README.md#-installation) to set up your development environment.

For testing and development, we recommend using the test data generator:
```bash
python manage.py create_testdata
```

This creates sample managers, parents, children, and work entries to test with.

## Code Style

We use `black`, `ruff`, and `isort` for code formatting and linting to maintain consistent code quality.

To verify that your code meets our standards without making changes:
```bash
black --diff --color --check .
ruff check
isort --diff --check .
```

**Note**: If `isort` and `black` conflict on formatting, follow `isort`'s import order but use `black`'s formatting style.

## Commits

Good commit practices help maintain a clear project history:

* **Write meaningful commit messages**: The message should serve as a short overview of the changes. If needed, add a detailed description in the commit body.
* **Keep commits self-contained**: Each commit should represent a logical unit of work that doesn't break the application.
* **Reference issues**: Include issue numbers when relevant (e.g., "Fix #123: Correct hour calculation")

## Pull Requests

Before submitting a pull request:

1. **Discuss major changes first**: For significant features or refactoring, please open an issue to discuss the approach before implementing.

2. **Keep PRs focused**: Create separate pull requests for each feature or bug fix rather than bundling multiple changes together.

3. **Ensure working state**: The PR should leave the software in a working, deployable state.

4. **Update documentation**: If your changes affect functionality described in the README, update it accordingly:
   - Badges (e.g., version numbers, status)
   - Screenshots, especially for new features
   - Overview and key features (if changed)
   - Requirements (if changed)
   - Description of user roles
   - Known limitations
   - Update the "Last updated" date at the bottom of README.md

5. **Clean up commits**: Squash similar/related commits to make review easier and keep the git history clean.

6. **Include visual evidence**: For UI changes, include both "before" and "after" screenshots to facilitate discussion and review.

7. **Run code quality checks**: Verify your code passes all [code style checks](#code-style) before marking the PR as ready for review.

## Reporting Bugs

When reporting bugs, please include:

- **Steps to reproduce** the issue
- **Expected behavior** vs. **actual behavior**
- **Environment details**: Django version, Python version, database type (PostgreSQL/SQLite)
- **Error messages** or logs if applicable
- **Screenshots** for visual bugs

## Suggesting Features

Feature suggestions are welcome! Please:

1. **Check existing issues** to avoid duplicates
2. **Open an issue** to discuss the feature before implementing
3. **Describe the use case**: Why is this feature needed? Who benefits?
4. **Propose implementation**: If you have ideas about how to implement it

## Versions and Releases

* To request a new version, open an issue for discussion
* Maintainers will tag the corresponding commit and update the [CHANGELOG](CHANGELOG.md) accordingly

## License

By contributing to PAPMA, you agree that your contributions will be licensed under the [GNU General Public License v3.0](LICENSE).

## Questions?

If you have questions about contributing, feel free to:
- Open an issue for discussion
- Contact the maintainer (response times may vary as this is a side project)

---

Thank you for contributing to PAPMA! 🎉
