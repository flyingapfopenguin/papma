# PAPMA - Parent Assisted Playgroup MAnagement

[![License: GPL-3.0](https://img.shields.io/badge/License-GPL3-yellow.svg)](https://www.gnu.org/licenses/gpl-3.0.en.html)
[![Django](https://img.shields.io/badge/Django-6.0+-green.svg)](https://www.djangoproject.com/)
[![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-purple.svg)](https://getbootstrap.com/)
[![Status](https://img.shields.io/badge/Status-Early%20Alpha-orange.svg)](https://github.com/flyingapfopenguin/papma)

A Django-based management system for parent-assisted playgroups to track required parent working hours and manage children's enrollment.

> ⚠️ **Early Alpha Status**: This project is in active development and not yet ready for production use. Features may change, bugs are expected, and documentation is incomplete. Use at your own risk!

[<img src="docs/screenshots/parent_hours_overview_manager.png" alt="Parental Work: Overview Manager" height="200">](https://github.com/flyingapfopenguin/papma/blob/main/docs/screenshots/parent_hours_overview_manager.png)
[<img src="docs/screenshots/parent_hours_detail_manager.png" alt="Parental Work: Detail View Manager" height="200">](https://github.com/flyingapfopenguin/papma/blob/main/docs/screenshots/parent_hours_detail_manager.png)
[<img src="docs/screenshots/parent_hours_pending_drafts_manager.png" alt="Parental Work: Pending Drafts Manager" height="200">](https://github.com/flyingapfopenguin/papma/blob/main/docs/screenshots/parent_hours_pending_drafts_manager.png)
[<img src="docs/screenshots/parent_hours_work_form_parent.png" alt="Parental Work: Work Form Parent" height="200">](https://github.com/flyingapfopenguin/papma/blob/main/docs/screenshots/parent_hours_work_form_parent.png)
[<img src="docs/screenshots/management_overview.png" alt="Management: Overview" height="200">](https://github.com/flyingapfopenguin/papma/blob/main/docs/screenshots/management_overview.png)
[<img src="docs/screenshots/management_child_form.png" alt="Management: Child Form" height="200">](https://github.com/flyingapfopenguin/papma/blob/main/docs/screenshots/management_child_form.png)

## 🎯 Overview

PAPMA helps playgroups where parents are required to contribute a certain number of working hours per month. The system tracks:

- **Children enrolled** in the playgroup with care periods
- **Required working hours** per child (e.g., 3 hours/month)
- **Work performed** by parents with draft/approval workflow
- **Hour balance calculations** showing deficit or surplus
- **Correction entries** for adjustments and initial balances

## ✨ Key Features

### For Parents
- 👀 **View hour balance** for their children
- ✍️ **Submit work entries** as drafts for manager approval
- 📊 **Track work history** with detailed breakdowns
- 👶 **Multiple children support** with individual balances per child

### For Managers
- 📈 **Dashboard overview** of all children sorted by hour deficit
- ✅ **Approve or reject** parent work submissions
- 👶 **Manage children** (add, edit, archive inactive children)
- ⚖️ **Add correction hours** for adjustments or initial balances
- ⏰ **Set custom hour requirements** for specific time periods
- 📋 **Pending drafts overview** for quick batch processing

## 📋 Requirements

- **Python** 3.12+
- **Django** 6.0+
- **Database**: PostgreSQL (recommended) or SQLite for development
- **Frontend**: Bootstrap 5.3 (loaded via CDN)
- a few **Python packages**, see `requirements.txt` for complete dependency list

## 🛠️ Installation

### 1. Clone the repository
```bash
git clone https://github.com/flyingapfopenguin/papma.git
cd papma
```

### 2. Create virtual environment
```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure database
For development, SQLite is used by default.
For production, edit `settings.py` with your PostgreSQL configuration, e.g.

Then run migrations:
```bash
python manage.py migrate
```

### 5. Collect static files
```bash
python manage.py collectstatic
```

### 6. Create superuser
```bash
python manage.py createsuperuser
```

### 7. Create user data

You have two options:

**Option A: Production setup**

Create the Manager group and user accounts manually:

```bash
python manage.py shell
```

```python
from django.contrib.auth.models import Group
Group.objects.create(name='Manager')
exit()
```

Then create user accounts via Django admin (`/admin`) and assign them (in the app) to children as needed.

**Option B: Test/Development setup**

Generate test users and sample data:

```bash
python manage.py create_testdata
```

This creates sample managers, parents, children, and work entries for testing.

### 8. Run development server
```bash
python manage.py runserver
```

### 9. Access the application
- Navigate to `http://127.0.0.1:8000`

## 🔑 User Roles

### Parents
- Regular Django users without special group membership
- Assigned to one or more children by managers
- Can submit work entries (saved as drafts)
- Can view their own children's hour balance and history
- Cannot see other families' data

### Managers
- Django users in the **"Manager"** group
- Full system access
- Can approve/reject work entries
- Can manage all children (add, edit, archive)
- Can add correction hours for adjustments
- See overview dashboard of all children with deficits highlighted

### Superusers
- Full Django admin access
- Can manage users, groups, and all system settings
- Typically used only for initial setup

## 🎨 Design Philosophy

- **Simple and clean**: Focus on functionality over fancy UI
- **Mobile-responsive**: Works on phones, tablets, and desktop
- **Clear visual feedback**: Color-coding for deficits, surpluses, pending items
- **Minimal dependencies**: Keep the tech stack lean and maintainable

## ⚠️ Known Limitations (Alpha)

This is early alpha software. Current limitations include:

- ❌ No Container based setup yet
- ❌ No individual configuration for your playgroup
- ❌ No email notifications (users must check dashboard manually)
- ❌ No automated tests
- ❌ No multi-language support

## 🤝 Contributing

Contributions are very welcome!
Here's how you can help:

1. **Report bugs**: Open an issue with detailed steps to reproduce.
2. **Report security issues**: See [SECURITY.md](SECURITY.md)
3. **Suggest features**: Start a discussion in Issues
4. **Submit pull requests**: For bug fixes or new features
5. **Improve documentation**: Help make the docs clearer

Please read our [Contributing Guide](CONTRIBUTING.md) to get started.

**Response Time**: This is a side project maintained in spare time. Responses may take a while.

## 📝 License

This project is licensed under the GNU General Public License v3.0 - see the [LICENSE](LICENSE) file for details.

### What this means:
- ✅ You can use this software for free
- ✅ You can modify and distribute it
- ✅ You must share your modifications under the same license
- ✅ You must include copyright and license notices

## 👥 Authors

**Initial Development**: [Jens Brandt](https://www.jensbrandt.de)

**Created for**: [Uni & Kind e.V.](https://www.uni-und-kind.rwth-aachen.de/)

---

**Remember**: This is alpha software. Expect bugs, breaking changes, and missing features. Do not use in production without thorough testing and customization for your specific needs. Always back up your data!

---

*Last updated: January 2026*
