# fairydust bedtime stories: a new bedtime story with your child in it, every night

> **Release:** next release of fairydust (backend) · **Kind:** service · **Owner:** damon-williams

## Problem

A parent at bedtime wants a fresh story that has their own child in it. Today they reread the same books or make one up while tired. The product can already write that story, but the story maker is one of eight mini-apps, sits behind a DUST balance, and runs on models from 2024.

## Evidence

- The app is live in the App Store with eight mini-apps; stories are one of them (from the code and the owner).
- Story text defaults to models released in 2024, and the model names are repeated in many places across the services (from the code).
- The backend has no test that runs without live services and no checks on pull requests (from the code).
- Assumption: parents want a personalized bedtime story often enough to come back on other nights. Validate by running the bet's command on today's data for a baseline, then again after the bedtime app ships.
- Assumption: the story maker is the mini-app worth keeping. Validate with the same baseline.

## Why build it, and why now

One job done well beats eight done loosely: a parent opens the app for one reason, at one time of day. The backend has not been touched in over a year, so the models are out of date and there is no safety net for change. A bedtime-only app in the App Store needs a backend that is current, tested, and focused on stories before the app work starts.

## Users and the job

- **Primary user:** a parent of a child roughly 2 to 10 years old, at bedtime, phone in hand.
- **Job:** When it is bedtime and my child asks for a story, I want to get a new calm story with my child in it within a minute or so, so I can read it aloud and end the day well.
- **Not for:** teachers and classrooms, older teens reading alone, people who want the other mini-apps (recipes, fortunes, games, images, videos).

## The bet

- **Hypothesis:** If we ship a bedtime-first story backend and the bedtime app on top of it, parents who make one story will come back and make stories on other nights, because a story with their own child in it is worth returning for.
- **Signal:** the share of story makers in the window who made stories on 3 or more different days.
- **Command:** `python scripts/bedtime_stats.py --days 14` prints the number of people who made a story in the last 14 days, the number who made stories on 3 or more different days, and that share as a percent. Phase 1 builds this command.
- **Threshold:** 30 percent.
- **Window:** the first 14 days after the bedtime app is in the App Store.
- **Wrong if:** the share is under 10 percent, or most story makers make exactly one story and never return.

## Outcome

- A bedtime story request returns a calm story that ends at sleep, fitted to the child's age, with the child and their chosen characters in it.
- Stories are written by current models, and the model for stories is named in one place.
- Every change to the backend is checked by one test command, on every pull request.
- The owner can read the bet's number at any time with one command.
- The app that is in the App Store today keeps working throughout.

## Invariants

- Every endpoint the live App Store version calls keeps its address, its inputs and the shape of its answers.
- Production changes only when the owner promotes them. Automated work lands on the staging branch and nowhere else.
- No user data is dropped or rewritten. Changes to stored data only add.
- Tests never call a real model, never need a key, and never need a running database.
- Stories for children keep the age and bedtime safety instructions that exist today. No change weakens them.
- DUST costs are decided on the server, never taken from the app.

## Acceptance

- [ ] `pytest` passes on a fresh checkout with no database, no cache server and no keys set, and runs on every pull request.
- [ ] `python scripts/bedtime_stats.py --days 14` prints the three numbers from the bet against the staging database.
- [ ] A story request that says nothing about bedtime comes back as a bedtime story: calm, no conflict or scares, ending with the child asleep or settling to sleep.
- [ ] A story request from the current App Store version still succeeds with an unchanged answer shape.
- [ ] Searching the backend for a 2024 model name finds none outside the one place models are named and the history of past usage.
- [ ] A story can include a stuffed animal as a character, by name.

## Phases

Phases go to the factory one at a time, each sliced into a few work items. Each phase leaves the product working.

### Phase 1: A safety net and a number

- **Proves:** the backend can be changed with confidence, and the bet can be measured before anything changes.
- **Outcome:** nothing a parent can see. The owner can run one command to test and one command to read today's baseline.
- **Acceptance:**
  - [ ] `pytest` passes with no database, no cache server and no keys; tests that need running services are skipped unless asked for.
  - [ ] That same command runs on every pull request to the staging branch and blocks a failing one.
  - [ ] `python scripts/bedtime_stats.py --days 14` exists and prints story makers, story makers with 3 or more days, and the percent, even when the numbers are zero.
  - [ ] One test sends a bedtime story request through story generation with the model faked, and shows the story app's configured model is the one asked for.
- **Before Phase 2 is filed:** Phase 1 is merged, the checks are green on the staging branch, and the owner has run the stats command once against staging and written the baseline into this file's Evidence section.

### Phase 2: Current models, named once

- **Proves:** moving to a newer model is a one-line change from now on.
- **Outcome:** stories on staging are written by current models; the cost table matches them.
- **Acceptance:**
  - [ ] The model for story text and the model for short helper calls are each named in exactly one place, and every default and fallback reads from it.
  - [ ] A test fails if a model name appears as a default anywhere else in the story path.
  - [ ] The cost table has an entry for every model that can be selected, and a test proves it.
  - [ ] A story generated on staging records a current model in its usage log.
  - [ ] Requests from the current App Store version still succeed, shown by a test on the existing request and answer shapes.
- **Before Phase 3 is filed:** Phase 2 is merged, staging has deployed, and one story generated on staging reads well to the owner.

### Phase 3: Bedtime first

- **Proves:** the backend writes a bedtime story by default, without the app having to ask for one.
- **Outcome:** a story request with no bedtime setting returns a calm story with a wind-down arc that ends at sleep, with wording fitted to the child's age band. A stuffed animal can be a character alongside people and pets.
- **Acceptance:**
  - [ ] A request that omits the bedtime setting is treated as a bedtime story; a request that explicitly turns it off still gets a regular story, so the live app behaves as before.
  - [ ] The bedtime instructions given to the model differ by age band and always ask for an ending at sleep, shown by tests on the instructions with the model faked.
  - [ ] A character can be marked as a stuffed animal, and the story instructions treat it as a beloved toy that can come alive in the story.
  - [ ] Existing saved stories and saved characters load unchanged.
- **Before Phase 4 is filed:** Phase 3 is merged, staging has deployed, and the owner has read three staging stories (toddler, preschool, early elementary) and found them fit for bedtime.

### Phase 4: The other mini-apps behind one switch

- **Proves:** the backend can become stories-only on the day the bedtime app replaces the old one, with no code change.
- **Outcome:** one setting turns the non-story mini-app endpoints off. It ships on, so the live app is untouched.
- **Acceptance:**
  - [ ] With the setting at its default, every endpoint that exists today still answers as before.
  - [ ] With the setting off, the non-story mini-app endpoints answer with a clear "retired" message, and story, character, sign-in and DUST endpoints still work.
  - [ ] Both positions are covered by tests.
- **Before the next release is filed:** Phase 4 is merged and the owner has flipped the setting on staging once and back.

## Non-goals

- Removing any mini-app's code, data or endpoints. That waits for the release after the bedtime app is live.
- Changes to the mobile app or the website. Each has its own release in its own repository.
- A separate user system or a separate DUST system for stories.
- Changing what stories cost in DUST, or removing DUST.
- Share links for stories, PDF or print export, and ready-made characters with themes.
- New image or video models.
- Merging anything to production. The owner does that.

## Open questions

- [ ] Confirm: the problem statement above. It is a draft written from the code and four short answers. Settled when the owner rewrites or approves it.
- [ ] Confirm: the bet's numbers (30 percent, 14 days, wrong under 10 percent). Settled once the Phase 1 baseline is known.
- [ ] Confirm: a "night" is counted as a calendar day in UTC. Settled by the owner; a local-time count needs each user's time zone.
- [ ] Confirm: the only part borrowed from the stuffed-animal story idea is stuffed animals as characters. Share links, print export and ready-made themed characters are left out. Settled by the owner naming which carry over.
- [ ] Confirm: DUST stays as it is for this release. Settled by the owner deciding whether the bedtime app charges DUST at all.
- [ ] Confirm: story text moves to the provider's current mid-tier model and helper calls to its current small model. Settled in Phase 2 by reading the provider's current model list and the owner's cost comfort.
- [ ] Confirm: Phase 4 (the switch) belongs in this release. Settled by the owner; it can move to the next release with nothing else changing.
- [ ] A content safety filter exists in the code but is not connected to story generation today; only the instructions to the model guard what a story contains. Settled by the owner deciding whether connecting it joins Phase 3.
- [ ] Which endpoints does the App Store version call? Treated as "all of them" until the mobile release narrows it.
