# WTC Code Clinics Booking System – Team Workflow & Task Distribution Guide

**🚀 Project Branching Strategy**
**🔒 Protected Branches**

#### Main (protected): This is the production-ready branch.

- No direct commits or pushes allowed.
- Only merge requests (MRs) from dev or other feature branches are allowed.

#### Dev (protected): Active development happens here.

- Features are merged here only after peer review and successful CI tests.
- This acts as a staging area before merging into main.


#### 👨‍💻 Feature Branches

- Each developer creates their own feature branch off dev for their assigned task.

``` bash
# Create your branch

$ git checkout dev
$ git pull origin dev
$ git checkout -b feature/<task-name>
```

##### 🔁 Merging Workflow

``` bash
# Add and push changes

$ git add .
$ git commit -m "Implement <feature-name>"
$ git push origin feature/<task-name>

# Create Merge Request on GitLab to merge into `dev`
```

✅ Before Merging:

- Code must be reviewed by at least one team member.
- Tests must pass using GitLab CI pipeline.
- No merge until approved – enforced by GitLab settings.

🧪 Pair Programming & TDD

- All major features use Test-Driven Development.
- Pair programming for testing:
	- One dev implements the feature.
	- One dev writes tests and reviews the logic.

#### 📋 Team Roles and Actionable Tasks

| Team Member       | Role       | Tasks       |
|-------------------|------------|-------------|
| Christopher (Lead)|Lead, Git Maintainer| 🛠 Set up GitLab repo, configure protected branches, CI/CD rules, assign tasks, manage merges|
Dev 1|Auth & Permissions|🔐 Implement login & user session🔐 Identify role (student/volunteer)🧪 Write unittest logic for auth🔍 Review PRs for feature branches|
Dev 2|Booking Logic|📅 Integrate Google Calendar APIs📌 Show Code Clinics slots📌 Allow booking🧪 Write TDD for booking features|
Dev 3|User Dashboard|🧭 Build dashboard (past/future bookings)🎯 Customize views per role📄 Profile logic (for volunteers)🧪 Unit test dashboard views|
Dev 4|CLI Interface + Testing|🖥 Build CLI menu flow per role🧪 Write automated CLI tests🔁 Pair on tests with other devs|

#### Rotations

|Feature Dev|Test Partner|Reviewer|
|-----------|------------|--------|
|Dev 1|Dev 2|entire team|
|Dev 2|Dev 3|
|Dev 3|Dev 4|
|Dev 4|Dev 1|

Rotate this every sprint to balance exposure.

#### 🧪 TDD and CI/CD Integration

We use unittest as the testing framework.

Tests are structured to match the flow diagram features (auth, booking, dashboard, etc).

Only feature-related tests are run by GitLab CI based on the changes pushed (CI picks up test files using patterns like test_*.py).

``` scripting
# .gitlab-ci.yml (simplified example)
test:
  script:
    - python3 -m unittest discover -s tests
```

📌 Summary for New Developers
- Create your branch off dev, not main.
- Implement your feature, write tests.
- Push your changes to your feature branch.
- Create a merge request to dev.
- Request peer review – your code must be approved.
- CI runs automatically, if green, then merge.
- The lead merges dev to main for release milestones.
