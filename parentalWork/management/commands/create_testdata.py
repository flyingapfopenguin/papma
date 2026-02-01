"""
Django Management Command to create test data for the daycare parent hours app

Run with: python manage.py create_testdata
"""

import random
from datetime import date, timedelta

from dateutil.relativedelta import relativedelta
from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand
from django.utils import timezone

from management.models import Child
from parentalWork.models import DifferentWorkingHours, WorkPerformed


class Command(BaseCommand):
    help = "Creates test data for the daycare parent hours app"

    def handle(self, *args, **options):
        self.stdout.write("Creating test data...")

        # Create manager account
        manager, created = User.objects.get_or_create(
            username="manager",
            defaults={
                "email": "manager@kita-example.de",
                "first_name": "Maria",
                "last_name": "Müller",
                "is_staff": False,
                "is_superuser": False,
            },
        )
        if created:
            manager.set_password("manager123")
            manager.save()
            self.stdout.write(f"Manager account created: {manager.username}")
        # Create manager group
        manager_group, _ = Group.objects.get_or_create(name="Manager")
        manager.groups.add(manager_group)
        manager.save()

        # Create parent accounts
        families = [
            {
                "parents": [("Anna", "Schmidt"), ("Tom", "Schmidt")],
                "children": ["Lisa Schmidt", "Max Schmidt"],
            },
            {
                "parents": [("Sarah", "Weber"), ("Michael", "Weber")],
                "children": ["Emma Weber"],
            },
            {"parents": [("Petra", "Müller")], "children": ["Leon Müller"]},
            {
                "parents": [("Julia", "Fischer"), ("Andreas", "Fischer")],
                "children": ["Sophie Fischer", "Noah Fischer"],
            },
            {"parents": [("Sandra", "Wagner")], "children": ["Mia Wagner"]},
            {
                "parents": [("Martin", "Becker"), ("Lisa", "Becker")],
                "children": ["Paul Becker"],
            },
        ]

        created_families = []

        for family_data in families:
            family_parents = []
            for first_name, last_name in family_data["parents"]:
                # Username format: vorname.nachname (lowercase)
                username = f"{first_name.lower()}.{last_name.lower()}"

                parent, created = User.objects.get_or_create(
                    username=username,
                    defaults={
                        "email": f"{username}@example.de",
                        "first_name": first_name,
                        "last_name": last_name,
                        "is_staff": False,
                        "is_superuser": False,
                    },
                )
                if created:
                    self.stdout.write(f"Parent account created: {parent.username}")
                    parent.set_password("parent123")
                    parent.save()
                family_parents.append(parent)

            created_families.append(
                {"parents": family_parents, "children_names": family_data["children"]}
            )

        self.stdout.write(
            f'{len([p for f in created_families for p in f["parents"]])} parent accounts created'
        )

        # Create children (maximum 3 years of care)
        today = date.today()
        created_children = []

        for family in created_families:
            for child_name in family["children_names"]:
                # Random start date between 6 months and 2 years ago, always 1st of month
                months_back = random.randint(6, 24)
                care_start = (today - relativedelta(months=months_back)).replace(day=1)

                # End date: either in the future or recently ended, always last day of month
                if random.choice([True, False, False]):  # 1/3 chance of ended care
                    # Recently ended - random month in the past
                    end_months_back = random.randint(1, 3)
                    end_date = today - relativedelta(months=end_months_back)
                    # Last day of the month
                    care_end = end_date + relativedelta(day=31)
                else:
                    # Future end date - random month ahead
                    end_months_ahead = random.randint(3, 12)
                    end_date = today + relativedelta(months=end_months_ahead)
                    # Last day of the month
                    care_end = end_date + relativedelta(day=31)

                # Random required hours per month: 2 or 3
                required_hours = random.choice([2, 3])

                child = Child.objects.create(
                    name=child_name,
                    careStart=care_start,
                    careEnd=care_end,
                    visible=True,
                    requiredHoursPerMonth=required_hours,
                )

                # Assign parents
                for parent in family["parents"]:
                    child.parents.add(parent)

                created_children.append(
                    {
                        "child": child,
                        "parents": family["parents"],
                        "required_hours": required_hours,
                        "months_in_care": 1
                        + relativedelta(today, care_start).months
                        + relativedelta(today, care_start).years * 12,
                    }
                )

        self.stdout.write(f"{len(created_children)} children created")

        # Create deviating working hours
        for child_data in created_children:
            child = child_data["child"]

            # Chance for deviating hours (e.g. parental leave, illness)
            if random.choice([True, False, False]):  # 1/3 chance
                # Period with 0 hours (e.g. parental leave) - always full months
                care_duration = relativedelta(
                    child.careEnd + timedelta(days=1), child.careStart
                )
                care_months = care_duration.months + care_duration.years * 12

                if care_months >= 4:  # Only if care period is at least 4 months
                    # Start of zero-hour period (1st of month)
                    start_month_offset = random.randint(1, max(1, care_months - 3))
                    different_start = (
                        child.careStart + relativedelta(months=start_month_offset)
                    ).replace(day=1)

                    # Duration 2-4 months, end at last day of month
                    duration_months = random.randint(
                        2, min(4, care_months - start_month_offset)
                    )
                    different_end = (
                        different_start
                        + relativedelta(months=duration_months)
                        + relativedelta(day=31)
                    )

                    # Only create if within valid timeframe
                    if different_end <= min(child.careEnd, today):
                        DifferentWorkingHours.objects.create(
                            child=child,
                            start=different_start,
                            end=different_end,
                            numberOfHours=0,
                        )

        self.stdout.write("Deviating working hours created")

        # Create performed work
        work_descriptions = [
            "Washing and folding laundry",
            "Shopping for daycare",
            "Cleaning group room",
            "Organizing and disinfecting toys",
            "Garden maintenance",
            "Fence repair",
            "Window cleaning",
            "Kitchen cleaning",
            "Book repair",
            "Playground sweeping",
            "Sorting craft materials",
            "Organizing cloakroom",
            "Cleaning toilets",
            "Sweeping courtyard",
            "Minor repairs",
            "Furniture assembly",
            "Making decorations",
            "Event preparation",
            "Cleanup after celebration",
            "Conducting inventory",
        ]

        for child_data in created_children:
            child = child_data["child"]
            parents = child_data["parents"]
            months_in_care = child_data["months_in_care"]
            required_hours = child_data["required_hours"]

            # Use child's individual required hours per month
            target_hours = months_in_care * required_hours

            # Random deviation for realistic account balance (-10 to +10)
            actual_hours = target_hours + random.randint(-10, 10)
            actual_hours = max(0, actual_hours)  # No negative hours

            # Distribute work sessions
            work_sessions = []
            remaining_hours = actual_hours

            while remaining_hours > 0:
                hours_this_session = min(remaining_hours, random.randint(1, 6))
                work_sessions.append(hours_this_session)
                remaining_hours -= hours_this_session

            # Distribute work sessions across care period
            care_days = (min(child.careEnd, today) - child.careStart).days

            for hours in work_sessions:
                # Random date within care period
                days_offset = random.randint(0, max(1, care_days - 1))
                work_date = child.careStart + timedelta(days=days_offset)

                # Only past dates
                if work_date <= today:
                    # Choose random parent
                    parent = random.choice(parents)

                    WorkPerformed.objects.create(
                        parent=parent,
                        child=child,
                        date=work_date,
                        description=random.choice(work_descriptions),
                        numberOfHours=hours,
                        draft=False,
                    )

        # Add some drafts
        current_children = list(filter(lambda cd: cd["child"].careEnd >= today, created_children))
        for _ in range(random.randint(3, 8)):
            child_data = random.choice(current_children)
            child = child_data["child"]
            parent = random.choice(child_data["parents"])

            # Random work date in the past (1-14 days ago)
            days_ago = random.randint(1, 14)
            work_datetime = timezone.now() - timedelta(days=days_ago)

            # createdAt is between work_datetime and now
            days_created_after_work = random.randint(0, days_ago - 1)
            minutes_created_after_work = random.randint(0, 24 * 60 - 1)
            created_at = work_datetime + timedelta(
                days=days_created_after_work, minutes=minutes_created_after_work
            )

            draft = WorkPerformed(
                parent=parent,
                child=child,
                date=work_datetime.date(),
                description=random.choice(work_descriptions),
                numberOfHours=random.randint(1, 4),
                draft=True,
            )
            draft.save()
            # Update createdAt after save (since it's auto_now_add)
            WorkPerformed.objects.filter(pk=draft.pk).update(createdAt=created_at)

        self.stdout.write("Performed work created")

        # Summary
        total_users = User.objects.count()
        total_children = Child.objects.count()
        total_work = WorkPerformed.objects.count()
        total_different_hours = DifferentWorkingHours.objects.count()

        self.stdout.write(
            self.style.SUCCESS(
                f"\nTest data successfully created:\n"
                f"- {total_users} users (1 manager, {total_users-1} parents)\n"
                f"- {total_children} children\n"
                f"- {total_work} work sessions\n"
                f"- {total_different_hours} deviating hour regulations\n"
                f"\nLogin credentials:\n"
                f'Manager: username="manager", password="manager123"\n'
                f'Parents: password="parent123" for all parent accounts'
            )
        )
