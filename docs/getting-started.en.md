# Offer Tracker User Guide

[日本語](getting-started.ja.md) · [中文](getting-started.zh-CN.md) · **English**

Offer Tracker is a tool that runs on your own computer and helps you manage the offers you receive during shūkatsu (job hunting in Japan). This guide starts with installing and starting the app, then explains every feature page by page and button by button.

## Contents

1. [How to use this guide](#1-how-to-use-this-guide)
    - [1-1 The shortest path to get started](#1-1-the-shortest-path-to-get-started)
    - [1-2 What each chapter covers](#1-2-what-each-chapter-covers)
    - [1-3 Conventions used in this guide](#1-3-conventions-used-in-this-guide)
2. [Before you start](#2-before-you-start)
    - [2-1 What you need](#2-1-what-you-need)
    - [2-2 What you need only for some features](#2-2-what-you-need-only-for-some-features)
    - [2-3 Getting the app](#2-3-getting-the-app)
3. [Starting, quitting and updating](#3-starting-quitting-and-updating)
    - [3-1 Starting](#3-1-starting)
    - [3-2 If the app fails to start](#3-2-if-the-app-fails-to-start)
    - [3-3 Quitting](#3-3-quitting)
    - [3-4 Updating the app](#3-4-updating-the-app)
    - [3-5 Optional environment variables](#3-5-optional-environment-variables)
    - [3-6 Security notes](#3-6-security-notes)
4. [First-run setup](#4-first-run-setup)
    - [4-1 What the screen shows](#4-1-what-the-screen-shows)
    - [4-2 Steps](#4-2-steps)
    - [4-3 Things that may happen](#4-3-things-that-may-happen)
    - [4-4 After setup](#4-4-after-setup)
5. [A tour of the interface](#5-a-tour-of-the-interface)
    - [5-1 Parts of the sidebar](#5-1-parts-of-the-sidebar)
    - [5-2 Navigation items](#5-2-navigation-items)
    - [5-3 Badges on navigation items](#5-3-badges-on-navigation-items)
    - [5-4 Collapsing and expanding the sidebar](#5-4-collapsing-and-expanding-the-sidebar)
    - [5-5 The "New offer" button](#5-5-the-new-offer-button)
    - [5-6 The new version notice](#5-6-the-new-version-notice)
    - [5-7 When the window is narrow](#5-7-when-the-window-is-narrow)
    - [5-8 Messages in the bottom-right corner](#5-8-messages-in-the-bottom-right-corner)
    - [5-9 Confirmation dialogs](#5-9-confirmation-dialogs)
    - [5-10 Using the User guide page](#5-10-using-the-user-guide-page)
6. [Settings](#6-settings)
    - [6-1 Opening the Settings page and how saving works](#6-1-opening-the-settings-page-and-how-saving-works)
    - [6-2 General](#6-2-general)
    - [6-3 Job sites](#6-3-job-sites)
    - [6-4 Gmail](#6-4-gmail)
    - [6-5 Calendar sync](#6-5-calendar-sync)
    - [6-6 AI model](#6-6-ai-model)
    - [6-7 System](#6-7-system)
    - [6-8 Slack notifications](#6-8-slack-notifications)
7. [Adding offers](#7-adding-offers)
    - [7-1 Syncing from a job site (OfferBox / TechOffer)](#7-1-syncing-from-a-job-site-offerbox--techoffer)
    - [7-2 Adding by hand](#7-2-adding-by-hand)
8. [Offer list](#8-offer-list)
    - [8-1 Filtering and sorting](#8-1-filtering-and-sorting)
    - [8-2 Each column of the table](#8-2-each-column-of-the-table)
9. [Offer detail page](#9-offer-detail-page)
    - [9-1 Opening the page and its layout](#9-1-opening-the-page-and-its-layout)
    - [9-2 Header information and buttons](#9-2-header-information-and-buttons)
    - [9-3 Selection status](#9-3-selection-status)
    - [9-4 Tabs at a glance](#9-4-tabs-at-a-glance)
    - [9-5 Overview tab](#9-5-overview-tab)
    - [9-6 Schedule tab](#9-6-schedule-tab)
    - [9-7 Images / Videos tab](#9-7-images--videos-tab)
    - [9-8 Notes tab](#9-8-notes-tab)
    - [9-9 Accepting or declining an offer on the job site](#9-9-accepting-or-declining-an-offer-on-the-job-site)
10. [AI features](#10-ai-features)
    - [10-1 Before you start](#10-1-before-you-start)
    - [10-2 Company research](#10-2-company-research)
    - [10-3 AI analysis](#10-3-ai-analysis)
    - [10-4 Messages tab](#10-4-messages-tab)
    - [10-5 Video and audio analysis](#10-5-video-and-audio-analysis)
    - [10-6 Automatic processing](#10-6-automatic-processing)
    - [10-7 When the AI fails](#10-7-when-the-ai-fails)
11. [Mail](#11-mail)
    - [11-1 Before you start](#11-1-before-you-start)
    - [11-2 Fetching mail](#11-2-fetching-mail)
    - [11-3 Does fetching mail change Gmail?](#11-3-does-fetching-mail-change-gmail)
    - [11-4 Layout of the Mail page](#11-4-layout-of-the-mail-page)
    - [11-5 Assigning mail to companies](#11-5-assigning-mail-to-companies)
    - [11-6 Mail in the offer details](#11-6-mail-in-the-offer-details)
    - [11-7 Replying, forwarding and composing](#11-7-replying-forwarding-and-composing)
    - [11-8 Replying and drafting with AI](#11-8-replying-and-drafting-with-ai)
    - [11-9 Scheduled sending and the outbox](#11-9-scheduled-sending-and-the-outbox)
    - [11-10 Replying to messages on job sites](#11-10-replying-to-messages-on-job-sites)
    - [11-11 AI learning your writing habits](#11-11-ai-learning-your-writing-habits)
    - [11-12 Things to keep in mind](#11-12-things-to-keep-in-mind)
12. [Calendar and reminders](#12-calendar-and-reminders)
    - [12-1 Opening the calendar and the page layout](#12-1-opening-the-calendar-and-the-page-layout)
    - [12-2 Viewing a day and a schedule](#12-2-viewing-a-day-and-a-schedule)
    - [12-3 Adding, editing and deleting schedules on the Calendar page](#12-3-adding-editing-and-deleting-schedules-on-the-calendar-page)
    - [12-4 Reminders and desktop notifications](#12-4-reminders-and-desktop-notifications)
    - [12-5 Behavior after syncing with an external calendar](#12-5-behavior-after-syncing-with-an-external-calendar)
13. [Overview (dashboard)](#13-overview-dashboard)
    - [13-1 Companies to deal with](#13-1-companies-to-deal-with)
    - [13-2 The five number cards](#13-2-the-five-number-cards)
    - [13-3 By status](#13-3-by-status)
    - [13-4 Offers received per month](#13-4-offers-received-per-month)
    - [13-5 Source performance](#13-5-source-performance)
    - [13-6 Upcoming schedule](#13-6-upcoming-schedule)
    - [13-7 Reply deadlines](#13-7-reply-deadlines)
    - [13-8 Next actions](#13-8-next-actions)
14. [Entry sheets](#14-entry-sheets)
    - [14-1 How the base version and company versions relate](#14-1-how-the-base-version-and-company-versions-relate)
    - [14-2 Layout of the "Entry sheets" page](#14-2-layout-of-the-entry-sheets-page)
    - [14-3 Filling in and auto-save](#14-3-filling-in-and-auto-save)
    - [14-4 The "Basic information" section](#14-4-the-basic-information-section)
    - [14-5 The "Education" section](#14-5-the-education-section)
    - [14-6 The "Other content" section](#14-6-the-other-content-section)
    - [14-7 Adding, renaming, reordering and deleting cards](#14-7-adding-renaming-reordering-and-deleting-cards)
    - [14-8 Creating a company version on the offer detail page](#14-8-creating-a-company-version-on-the-offer-detail-page)
    - [14-9 The company version editor](#14-9-the-company-version-editor)
    - [14-10 Comparing with the base version and restoring](#14-10-comparing-with-the-base-version-and-restoring)
    - [14-11 Adding and deleting modules for this company only](#14-11-adding-and-deleting-modules-for-this-company-only)
    - [14-12 Rewriting for a company with AI](#14-12-rewriting-for-a-company-with-ai)
    - [14-13 Deleting and re-creating a company version](#14-13-deleting-and-re-creating-a-company-version)
    - [14-14 Things to keep in mind](#14-14-things-to-keep-in-mind)
15. [Questions to ask](#15-questions-to-ask)
    - [15-1 How to open it](#15-1-how-to-open-it)
    - [15-2 Page layout](#15-2-page-layout)
    - [15-3 General questions and company questions](#15-3-general-questions-and-company-questions)
    - [15-4 Loading suggested questions](#15-4-loading-suggested-questions)
    - [15-5 Adding a question](#15-5-adding-a-question)
    - [15-6 Editing, marking as key, copying and deleting](#15-6-editing-marking-as-key-copying-and-deleting)
    - [15-7 Viewing by scope: general questions and company questions](#15-7-viewing-by-scope-general-questions-and-company-questions)
    - [15-8 Searching and filtering](#15-8-searching-and-filtering)
    - [15-9 The order of questions](#15-9-the-order-of-questions)
    - [15-10 Generating company questions from research with AI](#15-10-generating-company-questions-from-research-with-ai)
    - [15-11 Recording their answers](#15-11-recording-their-answers)
    - [15-12 Things to keep in mind](#15-12-things-to-keep-in-mind)
16. [Where data is stored and backups](#16-where-data-is-stored-and-backups)
    - [16-1 Where the data is stored](#16-1-where-the-data-is-stored)
    - [16-2 What is in the data folder](#16-2-what-is-in-the-data-folder)
    - [16-3 Backing up](#16-3-backing-up)
    - [16-4 Restoring from a backup](#16-4-restoring-from-a-backup)
    - [16-5 Moving to another computer or folder](#16-5-moving-to-another-computer-or-folder)
    - [16-6 Resetting (clearing all data)](#16-6-resetting-clearing-all-data)
    - [16-7 Privacy notes](#16-7-privacy-notes)
17. [Frequently asked questions (FAQ)](#17-frequently-asked-questions-faq)
    - [17-1 Starting and updating](#17-1-starting-and-updating)
    - [17-2 First-run setup and the interface](#17-2-first-run-setup-and-the-interface)
    - [17-3 AI setup](#17-3-ai-setup)
    - [17-4 Syncing offers](#17-4-syncing-offers)
    - [17-5 Offer list and details](#17-5-offer-list-and-details)
    - [17-6 Company research and AI analysis](#17-6-company-research-and-ai-analysis)
    - [17-7 Mail](#17-7-mail)
    - [17-8 Calendar and reminders](#17-8-calendar-and-reminders)
    - [17-9 Entry sheets and questions to ask](#17-9-entry-sheets-and-questions-to-ask)

---

## 1. How to use this guide

This guide explains how to use Offer Tracker page by page and button by button, in the order "prepare → start → first-run setup → configure each feature → everyday use". The first time, read it from the beginning through the "Settings" chapter. After that, when something is unclear, jump straight to the relevant chapter from the contents.

### 1-1. The shortest path to get started

Only two steps are required: starting the app and the first-run setup. Configure the rest according to the features you want to use.

| Step | Required / optional | What you can do afterwards | Explained in |
|---|---|---|---|
| Prepare and start the app | **Required** | — | [Chapter 2 Before you start](#2-before-you-start), [Chapter 3 Starting, quitting and updating](#3-starting-quitting-and-updating) |
| First-run setup (language, education) | **Required** | Start using the app | [Chapter 4 First-run setup](#4-first-run-setup) |
| Configure an AI model (DeepSeek or ChatGPT) | Recommended | Company research, AI analysis of messages and mail (collecting to-dos and schedule candidates), AI drafting of mail and site messages, AI rewriting of ES, generating questions to ask, video and audio analysis | [6-6 AI model](#6-6-ai-model) |
| Configure job sites (OfferBox / TechOffer) | Optional | Import offers, job descriptions and site messages; send site messages and accept / decline offers from the app. You can sync without saving your account and password (you log in by hand in a Chrome window that opens each time); once they are saved, sync logs in automatically in the background, and you can use scheduled sync and scheduled sending of site messages | [6-3 Job sites](#6-3-job-sites) |
| Configure Gmail | Optional | Import mail and assign it to companies; write, reply to, forward and schedule mail in the app | [6-4 Gmail](#6-4-gmail) |
| Configure calendar sync (Google Calendar / iCloud) | Optional | Interviews and other events sync both ways with Google Calendar or Apple Calendar (iCloud), so you can also see them in the calendar app on your phone | [6-5 Calendar sync](#6-5-calendar-sync) |
| Configure Slack notifications | Optional | New mail, new job-site messages, new schedules and schedule reminders are posted to your Slack channel, so you see them on your phone too | [6-8 Slack notifications](#6-8-slack-notifications) |
| Add your first offer | — | Start tracking your selection progress | [Chapter 7 Adding offers](#7-adding-offers) |

The app is usable with only the first two steps done: adding offers by hand, managing statuses and schedules, writing your ES (entry sheet), and organizing questions to ask do not need any external service.

### 1-2. What each chapter covers

| What you want to do | Chapter to read |
|---|---|
| Install, start, quit and update the app | [Chapter 2 Before you start](#2-before-you-start), [Chapter 3 Starting, quitting and updating](#3-starting-quitting-and-updating) |
| Find out where each menu in the interface leads | [Chapter 5 A tour of the interface](#5-a-tour-of-the-interface) |
| Connect AI, job sites, mail and calendars | [Chapter 6 Settings](#6-settings) |
| Add offers (by sync or by hand) | [Chapter 7 Adding offers](#7-adding-offers) |
| Find, filter and compare all offers | [Chapter 8 Offer list](#8-offer-list) |
| Manage a company's status, schedule, files and notes | [Chapter 9 Offer detail page](#9-offer-detail-page) |
| Let AI research a company and collect to-dos from messages | [Chapter 10 AI features](#10-ai-features) |
| Send and receive mail, have AI draft replies | [Chapter 11 Mail](#11-mail) |
| See the schedules of all companies, set reminders | [Chapter 12 Calendar and reminders](#12-calendar-and-reminders) |
| See your overall progress at a glance | [Chapter 13 Overview (dashboard)](#13-overview-dashboard) |
| Write your ES and prepare a version for each company | [Chapter 14 Entry sheets](#14-entry-sheets) |
| Prepare the questions you ask at interviews | [Chapter 15 Questions to ask](#15-questions-to-ask) |
| Back up, move or erase your data | [Chapter 16 Where data is stored and backups](#16-where-data-is-stored-and-backups) |
| Run into a problem | [Chapter 17 Frequently asked questions (FAQ)](#17-frequently-asked-questions-faq) |

### 1-3. Conventions used in this guide

- Text in double quotes is shown **exactly as written** in the interface, for example "Settings" and "Offer list".
- **Bold text** marks a button you click, for example **Save**.
- Follow numbered steps (1, 2, 3, ...) in order.
- There are five kinds of colored callout boxes:

| Callout | Meaning |
|---|---|
| Note | Extra information that helps you understand |
| Tip | An easier way to do something |
| Important | A prerequisite that easily leads to mistakes if you do not know it |
| Warning | Something that may interrupt work in progress or cause results you do not want |
| Caution | Concerns data loss, privacy or costs; be sure to read it |

> [!NOTE]
> The screenshots in this guide use anonymized sample data. Company names, people's names and email addresses are not real. The screenshots show the Chinese interface; when you switch to English, the page layout and button positions are exactly the same and only the text changes to English. For button names, follow the text of this guide.
>
> Every step inside the app comes with a screenshot. Steps outside the app (typing commands in a terminal, finding files in a folder window, working on external websites such as Google, DeepSeek or OpenAI, notifications or dialogs shown by the operating system) are described in text only, because those screens differ by operating system and browser and change when websites are redesigned.

---

## 2. Before you start

Offer Tracker is an app that runs on your own computer: you run a start script on your computer, then open a local address in your browser to use it. It is not a website. There is no account to register and no login password, and all your data stays on your computer.

### 2-1. What you need

- **Git**: for downloading and updating the app. Windows: <https://git-scm.com/download/win>; macOS: run `xcode-select --install` in Terminal.
- **Google Chrome**: used for syncing with OfferBox / TechOffer. <https://www.google.com/chrome/>

### 2-2. What you need only for some features

You need these only when you use the matching feature, so you can prepare them later.

| What to prepare | Feature | Explained in |
|---|---|---|
| A DeepSeek API Key, or a ChatGPT account | AI features such as company research and AI analysis | [6-6 AI model](#6-6-ai-model) |
| An OfferBox / TechOffer account | Importing offers automatically | [6-3 Job sites](#6-3-job-sites) |
| A Gmail "app password" | Importing, sending and receiving mail | [6-4 Gmail](#6-4-gmail) |
| A Google Cloud OAuth client, or an Apple "App-specific password" | Calendar sync | [6-5 Calendar sync](#6-5-calendar-sync) |
| A Slack workspace where you can create apps | Slack notifications | [6-8 Slack notifications](#6-8-slack-notifications) |

### 2-3. Getting the app

Downloading with Git is recommended, because only then can you update with one click later.

#### Downloading with Git (recommended)

1. Open a terminal. On macOS, open "Terminal"; on Windows, open "Command Prompt" or "PowerShell".

2. Use `cd` to go to the folder where you want to keep the app (for example "Documents").
3. Run the command below. It creates a folder named `offerTracker` in the current location.

   ```bash
   git clone https://github.com/henntaidesu/offerTracker.git
   ```

4. From now on, you start and update the app inside this `offerTracker` folder.

You can also combine "download" and "first start" into one command:

macOS:

```bash
git clone https://github.com/henntaidesu/offerTracker.git && cd offerTracker && ./mac-start.sh
```

Windows:

```bat
cmd /c "git clone https://github.com/henntaidesu/offerTracker.git && cd offerTracker && windows-start.bat"
```

For what you see after running the command and the next steps, see [3-1 Starting](#3-1-starting).

#### Downloading a ZIP file instead of using Git

If you download the ZIP file from the GitHub page and extract it, you can also start and use the app with the start script. There is only one difference: a folder obtained this way **cannot be updated**.

- When you run the update script, it shows a line that starts with `[ERROR]` and contains `is not a git checkout`, then ends.
- In the "System" card on the "Settings" page, "Version" shows in red: "The app folder is not a git checkout (get it with git clone), so it cannot update itself".

To update, you have to download the app again and move `backend/data` from the old folder into it (see [16-5 Moving to another computer or folder](#16-5-moving-to-another-computer-or-folder)).

![An app obtained as a ZIP file cannot update itself](images/guide/ch02-no-repo.png)

---

## 3. Starting, quitting and updating

### 3-1. Starting

1. Run the start script.
   - macOS: open "Terminal", go to the app folder and run:

     ```bash
     ./mac-start.sh
     ```

   - Windows: double-click **`windows-start.bat`** in the app folder. A black command window appears.

2. When you see the following in the window, startup is complete. The first start takes **a few minutes**: the script automatically downloads Python and Node.js (only when your computer has no suitable version; they go into `.tools/` in the app folder and are not installed into the system), installs the components the app needs, and creates the database in `backend/data/`. From the second start on, it is much faster.

   ```text
   ========================================
     Frontend:  http://localhost:10010
     Backend :  http://localhost:10011  (API docs: /docs)
   ========================================
   ```

3. Open **<http://localhost:10010>** in your browser. The app does not open the browser for you.

Keep the start window open while you use the app (you can minimize it).

> [!NOTE]
> If a red message "Cannot reach the backend……" appears on the page, the backend is not ready yet; wait a few seconds and press F5 to reload. On the first start, the "Welcome" screen pops up automatically once the backend is ready.

> [!IMPORTANT]
> Automatic processing such as scheduled sync, scheduled mail fetch, auto-analyze, auto company research, schedule send and the automatic update check works **only while the app is running**. Event reminders also need the app page to be open in your browser.

### 3-2. If the app fails to start

When an error occurs, the window shows a line starting with `[ERROR]` (on Windows, the window stops at "Press any key to continue").

| Message in the window | What to do |
|---|---|
| `[ERROR] Port 10010 is already in use: ...` | The app is already running. Just open <http://localhost:10010>; if you want to restart, close the other start window first. |
| `[ERROR] Downloading Python failed ...` / `Downloading Node.js failed ...` / `Download failed ...` | The download failed. Check your network and start again, or install Python 3.10 or later and Node.js 20.x from 20.19, or 22.12 or later yourself; the start script uses them directly. |
| `[ERROR] Failed to create the virtualenv.` | Delete `.venv` in the app folder and start again. |
| `[ERROR] pip install failed.` / `[ERROR] npm install failed ...` | Installing the components failed, usually because of a network problem. Start again to retry. |
| `[ERROR] Backend exited during startup ...` / `[ERROR] The frontend dev server stopped with an error ...` | The reason is shown above this line. After reading it, start again. |

You can safely delete `.tools/` and `.venv/`; they are prepared again on the next start.

### 3-3. Quitting

- macOS: press **Ctrl + C** in the terminal you used to start.
- Windows: close the black window (or press **Ctrl + C**).

The frontend and backend stop together. Closing only the browser tab does **not** quit the app. If a sync, company research or AI analysis is in progress when you quit, it is interrupted.

### 3-4. Updating the app

An update only updates the program itself and **does not touch your data** (`backend/data/`). Only an app obtained with `git clone` can be updated.

#### How the app tells you about a new version

By default the app checks GitHub for a new version once a day. When a new version is found, a notice "New version available (N updates)" appears at the bottom of the left menu, and a blue "↑" mark appears next to "Settings". Click **View and update** to open the "System" card on the "Settings" page; click **Later** to hide the notice, and you are not notified about the same version again.

![The notice in the sidebar when a new version is found](images/guide/ch03-update-notice.png)

#### Updating manually in the app

1. Open **Settings** and scroll down to the **System** card at the bottom.

   ![The "System" card at the bottom of the "Settings" page](images/guide/ch03-system-card.png)

2. Click **Check for updates**. If there is a new version, the updates are listed; if not, "Up to date" is shown and the "Update" button is grayed out.

   ![What is shown when a new version is found](images/guide/ch03-update-found.png)

3. Click **Update**, then click **Update** in the confirmation dialog.

   ![The confirmation dialog after clicking "Update"](images/guide/ch03-update-confirm.png)

4. When the update finishes, the backend restarts automatically, the bottom-right corner shows "Update complete. Reloading the page", and the page reloads automatically.

   ![Update complete; the page reloads automatically](images/guide/ch03-update-done.png)

#### Automatic updates

This is the "Automatic updates" row, also in the "System" card. Changes are saved immediately.

| Control | Options | Default | What it does |
|---|---|---|---|
| Drop-down list | "Off", "Every 1 d", "Every 3 d", "Every 7 d" | "Every 1 d" | How often to check for a new version. With "Off" there is no automatic check, and the buttons to its right are hidden. |
| Segmented buttons | "Notify only", "Install" | "Notify only" | "Notify only": a new version is shown in the sidebar and installed only when you click **Update**. "Install": a new version is installed as soon as it is found and the backend restarts. |

> [!WARNING]
> Automatic update may restart the backend at any time, which interrupts any sync, company research or AI analysis in progress. If that bothers you, keep it "Off" and update manually at a time you choose.

#### Updating with the update script

You can update without opening the app page, even while the app is running.

1. On Windows, double-click **`windows-update.bat`**; on macOS, run `./mac-update.sh` in Terminal.
2. If there is a new version, the script lists the changes and asks `Update now? ... [Y/n]`; press **Enter** to start.
3. When the update finishes, the script stops the running app and starts it again **in this window**. From then on, this window is the new start window. Go back to the browser and reload the page.

#### If the update fails

| Message | What to do |
|---|---|
| "git was not found……" / `[ERROR] git not found` | Install Git as described in [2-1 What you need](#2-1-what-you-need), then restart the app. |
| "The app folder is not a git checkout……" / `is not a git checkout` | The app was obtained by downloading a ZIP file, so it cannot be updated online. |
| "Checking for updates failed", "The update timed out", "git failed" / `git fetch failed` | Usually a network problem. Try again later. |
| "These files have local changes……" / `These files have local changes` | The app's program files have been changed. Undo the changes, or run `git stash`, then try again. |
| "There are N local commits that are not on the server……" | The app folder contains commits you made yourself, which you need to handle with Git yourself. |
| "The code was updated, but installing dependencies (pip or npm) failed……" / `pip install failed` / `npm install failed` | Quit the app and install them by hand in the app folder: for pip, run `.venv\Scripts\python.exe -m pip install -r backend/requirements.txt` (Windows) or `.venv/bin/python -m pip install -r backend/requirements.txt` (macOS); for npm, run `cd frontend && npm install`. Then start the app again. |
| "The backend did not restart by itself……" | Quit and run the start script again. |

### 3-5. Optional environment variables

Startup options for advanced users; you normally do not need them. Set them in the **same terminal window** where you run the start script, then run the start script (on Windows, run it from "Command Prompt"; variables are not passed along when you start by double-clicking).

| Variable | What it does | Default |
|---|---|---|
| `OFFER_DB` | The location of the database file. Uploaded images, videos and audio (`images/`), company logos (`logos/`) and attachments of mail waiting to be sent (`outbox_files/`) are also placed in its folder; other files, such as logs, stay in `backend/data`. | `backend/data/offers.db` |
| `DEEPSEEK_API_KEY` | Your DeepSeek API Key. It takes precedence over the key entered on the "Settings" page. | Not set |
| `DEEPSEEK_MODEL` | The DeepSeek model used when you have not yet chosen a model on the "Settings" page. | `deepseek-chat` |
| `DEEPSEEK_BASE_URL` | The address of the DeepSeek API. | `https://api.deepseek.com` |

Example (macOS):

```bash
export OFFER_DB="/Users/yourname/Documents/offers.db"
./mac-start.sh
```

Example (Windows Command Prompt):

```bat
set OFFER_DB=D:\MyData\offers.db
windows-start.bat
```

### 3-6. Security notes

> [!CAUTION]
> By default only the computer running the app can open it. After you turn on "Allow other devices" in Settings → System, other devices on the same network (the same Wi-Fi) can also open the app at "your computer's IP address:10010", and the app has **no login password**: they can see and change all of your data. Turn it on only on a network you trust, such as your home network, and turn it off when you do not need it.

---

## 4. First-run setup

When the app has never been set up (just downloaded, with no data yet), the whole page is covered by the "Welcome" screen the first time you open it in the browser. This screen has no close button and pressing Esc does not close it: you cannot use any feature of the app until you complete it.

![The first-run setup screen is in Japanese when it first appears](images/guide/ch04-setup-initial.png)

> [!NOTE]
> If this browser has opened the app before and saved an interface language, the screen appears in that language with it preselected; otherwise the screen appears in **Japanese** at first (the title is "ようこそ"), with "日本語" preselected. "Master" is selected for education by default. Click "English" and the whole screen switches to English immediately.

### 4-1. What the screen shows

| Position | Content |
|---|---|
| Top | The app name "◆ Offer Tracker" |
| Title | "Welcome" |
| Description | "Before you start, choose the interface language and your education level." |
| "Language" | Three buttons side by side: "日本語", "中文", "English"; by default the interface language saved in this browser is selected, or "日本語" if there is none |
| "Education" | Three buttons side by side: "Bachelor", "Master", "Doctorate"; "Master" is selected by default |
| Bottom right | **Get started** button |

The selected button has a blue border and a light blue background.

![The first-run setup screen after switching to Chinese](images/guide/ch04-setup-zh.png)

### 4-2. Steps

1. Under "Language", click the language you want to use.
   - The screen switches to that language as soon as you click, so you can read the rest in a language you are comfortable with. Nothing is saved yet (the interface language, too, is saved only when you click "Confirm" in step 4), so you can change it freely.
   - The language you choose here is used for two things: the **interface language**, and the **AI output language**, that is, the language in which AI analyses, company research and other results are written.

   ![Step 1: choose a language](images/guide/ch04-setup-pick-language.png)

2. Under "Education", check your education level: "Master" is selected by default; if that is not yours, click "Bachelor" or "Doctorate". When company research looks up salaries, it picks the starting salary (shoninkyu, the salary for new graduates) for the level chosen here.

   ![Step 2: choose your education level](images/guide/ch04-setup-pick-degree.png)

3. Click **Get started** in the bottom-right corner.

   ![Step 3: click "Get started"](images/guide/ch04-setup-start.png)

4. A confirmation dialog titled "Confirm language" appears with the text "AI analyses, company research and other AI output will be written in “(the language you chose)”. You can change this later in Settings. Continue?".

   ![Step 4: confirm the AI output language](images/guide/ch04-setup-confirm.png)

   - Click **Confirm**: saves and completes the setup. While saving, the "Get started" button changes to "Saving…" and cannot be clicked.
   - Click **Cancel**, click the "✕" in the top-right corner, press Esc, or click the dark area outside the dialog: you return to the "Welcome" screen and can choose again.

5. When saving succeeds, the "Welcome" screen disappears, "Setup complete" appears in the bottom-right corner, and the app's pages are shown (usually the "Overview" page). First-run setup is now done.

   ![Entering the app after setup](images/guide/ch04-setup-done.png)

### 4-3. Things that may happen

- Saving fails (for example, the backend is not running at that moment): a red message appears in the bottom-right corner (when the backend cannot be reached, it is "Cannot reach the backend: it may still be starting up, or it has stopped. ……"), and the "Welcome" screen stays. Fix the problem and click **Get started** again.

  ![The message shown when saving fails](images/guide/ch04-setup-failed.png)

- You have two tabs open and already completed setup in the other tab: when you click "Confirm" in this tab, nothing is saved again; the "Welcome" screen simply closes and "Setup complete" is not shown. The AI output language and education level from the setup completed first are used; this tab's interface language stays as the language you just clicked here.
- If the page opens too early, before the backend is ready, the "Welcome" screen pops up automatically once the backend is ready, so you do not need to reload by hand.

### 4-4. After setup

- First-run setup appears only **once**. It does not appear again when you open the app later, or open it in another browser.
- Both settings can be changed later in the "General" card on the "Settings" page; see [6-2 General](#6-2-general):
  - "Interface language": affects only the current browser; it switches as soon as you click.
  - "AI output language": asks you to confirm again when you change it.
  - "Education".
- The interface language is remembered in the browser. When you open the app in a browser you have not used it with before, the interface is shown in the "AI output language"; you can switch it separately in "Settings".
- The only way to see the "Welcome" screen again is to erase your data; see [16-6 Resetting (clearing all data)](#16-6-resetting-clearing-all-data).

![You can change these three later in "Settings" → "General"](images/guide/ch04-general-card.png)

Next, we recommend configuring AI and the services you want to use; see [6-6 AI model](#6-6-ai-model).

---

## 5. A tour of the interface

The interface has two areas: on the left is the fixed **sidebar** (menu), and on the right is the content of the current page. The whole interface uses a dark theme.

![The overall layout: sidebar on the left, page content on the right](images/guide/ch05-layout.png)

### 5-1. Parts of the sidebar

From top to bottom:

1. The app name "◆ Offer Tracker", with the collapse / expand button ("«" or "»") to its right.
2. 9 navigation items; click one to switch the page on the right. The current page is highlighted (light blue background, with the icon turning blue).
3. The new version notice (only when a new version is found).
4. The blue **＋ New offer** button at the very bottom.

![Parts of the sidebar](images/guide/ch05-sidebar.png)

### 5-2. Navigation items

| Icon | Navigation item | Page it opens | Details |
|---|---|---|---|
| ▦ | "Overview" | Dashboard: counts, status breakdown, upcoming schedule, reply deadlines, next actions and more | [Chapter 13 Overview (dashboard)](#13-overview-dashboard) |
| ☰ | "Offer list" | A list of all offers; click a row to open that offer's detail page | [Chapter 8 Offer list](#8-offer-list) |
| ▤ | "Calendar" | A calendar that combines the schedules of all companies | [Chapter 12 Calendar and reminders](#12-calendar-and-reminders) |
| ✉ | "Mail" | Mail imported from Gmail, plus writing and replying to mail | [Chapter 11 Mail](#11-mail) |
| ✎ | "Entry sheets" | Filling in and managing your ES (entry sheet) | [Chapter 14 Entry sheets](#14-entry-sheets) |
| ？ | "Questions to ask" | Organizing the questions you want to ask companies at interviews | [Chapter 15 Questions to ask](#15-questions-to-ask) |
| ✦ | "Ask AI" | Ask the AI about your whole job hunt, not one company: what to do this week, which company comes first, how the companies compare. The AI sees the status, to-dos and schedule of every company and your ES; name a company in your question (its first few characters are enough) and it also gets everything about that company. Works like the Ask AI tab of an offer (past conversations on the left, images and files can be attached) | — |
| ⓘ | "User guide" | This guide | See [5-10 Using the User guide page](#5-10-using-the-user-guide-page) below |
| ⚙ | "Settings" | All configuration: language, AI, job sites, mail, calendar sync, system updates and more | [Chapter 6 Settings](#6-settings) |

- When you open an offer's detail page, "Offer list" stays highlighted.
- If you type an address that does not exist into the browser's address bar, you are taken back to the "Overview" page automatically.

### 5-3. Badges on navigation items

| Position | Appearance | Meaning |
|---|---|---|
| Right of "Calendar" | Black number on an orange-yellow rounded background | The number of today's events that are not yet done (including multi-day events that started earlier and are still going on today). Not shown when there are none. Refreshes automatically every minute while the app page is open. |
| Right of "Settings" | White "↑" on a blue rounded background | A new version was found. Hovering over it shows "New version available (N updates)". Disappears once the update is done. |

![The two kinds of badges on navigation items](images/guide/ch05-nav-badges.png)

### 5-4. Collapsing and expanding the sidebar

- Click **«** to the right of the app name (hovering shows "Collapse navigation"): the sidebar becomes narrow and shows only icons, leaving more room for the page on the right.
- When collapsed, click **»** (hovering shows "Expand navigation"): the sidebar returns to normal.
- While collapsed:
  - The app name shows only "◆", with the "»" button below it.
  - Navigation items show only icons; hovering over an icon shows its name.
  - The "New offer" button shows only "＋"; hovering shows "New offer".
  - Badges are shown smaller at the top-right of the icons.
  - The new version notice is not shown (the "↑" on "Settings" remains).
- The collapsed / expanded state is remembered in the current browser and kept the next time you open the app.

![The collapsed sidebar: icons only](images/guide/ch05-sidebar-collapsed.png)

### 5-5. The "New offer" button

You can click **＋ New offer** at the very bottom of the sidebar from any page.

1. Clicking it opens a form titled "New offer".

   ![Clicking "＋ New offer" opens the form](images/guide/ch05-new-offer-button.png)

2. Fill it in and click **Save** in the bottom-right corner of the form. When saving succeeds, the form closes and you are taken to the new offer's detail page automatically.

   ![After saving, the new offer's detail page opens automatically](images/guide/ch05-new-offer-saved.png)

3. If you do not want to add the offer, click **Cancel**, click the "✕" in the top-right corner, or press **Esc** to close the form. Nothing is kept.

> [!WARNING]
> Clicking the dark area outside the form also closes it, and anything you have filled in is not kept. Be careful not to click outside the form while you are filling it in.

For how to fill in each field of the form, see [7-2 Adding by hand](#7-2-adding-by-hand).

### 5-6. The new version notice

When a new version is found, a notice appears above the "New offer" button, showing "New version available (N updates)" and two buttons, **View and update** and **Later**. For details, see [How the app tells you about a new version](#how-the-app-tells-you-about-a-new-version).

![The new version notice at the bottom of the sidebar](images/guide/ch05-update-note.png)

### 5-7. When the window is narrow

When the browser window is 760 pixels wide or less (for example, when you drag the window very narrow), the sidebar becomes a two-row bar fixed at the **top** of the page: the first row has "◆" on the left and the "New offer" button on the right; the second row holds the navigation items side by side, and when they do not fit you can swipe left and right (or scroll sideways with a trackpad) to see them. The collapse button and the new version notice are not shown.

![In a very narrow window the sidebar becomes a two-row bar at the top](images/guide/ch05-narrow-topbar.png)

### 5-8. Messages in the bottom-right corner

After many actions, a small message pops up in the bottom-right corner of the page (for example "Saved" or "Setup complete"). The message is a small dark box, and the color of the bar on its left shows what kind it is:

| Left bar | Meaning | How long it stays |
|---|---|---|
| Green | The action succeeded, or a general notification | Disappears automatically after about 3 seconds |
| Red | The action failed or an error occurred; the text is the reason for the failure (when the backend is not running, it is "Cannot reach the backend: it may still be starting up, or it has stopped. ……") | Disappears automatically after about 3 seconds |
| Orange-yellow, text starting with "⏰" | Event reminder | Disappears automatically after 12 seconds |

![A success message (green)](images/guide/ch05-toast-ok.png)

![A failure message (red)](images/guide/ch05-toast-err.png)

![An event reminder (orange-yellow)](images/guide/ch05-toast-remind.png)

- You do not need to close messages yourself. When there are several at once, they stack vertically, with the newest at the bottom.
- Some messages have a button in blue text on the right: the message shown after sending mail immediately has **Undo**. Clicking it recalls the mail and closes the message right away. This message stays for the number of seconds set for "Undo send" in "Settings"; once it disappears, you can no longer click it.

  ![A message with a button: you can "Undo" after sending mail](images/guide/ch05-toast-undo.png)

- Red messages disappear quickly. If you missed one, repeat the action to see it again.

### 5-9. Confirmation dialogs

Before actions that cannot easily be undone, such as deleting, overwriting or updating, a confirmation dialog appears: the page darkens and the dialog appears at the top center of the page. All confirmation dialogs work the same way:

| Part | Description |
|---|---|
| Title | "Please confirm" by default; some actions show their own title (such as "Confirm language" or "Update") |
| Body | Explains what is about to happen |
| **Cancel** button | Gives up and does nothing |
| Confirm button on the right | **OK** by default; some actions show the specific action (such as "Update" or "Delete"). White text on blue means a normal action; **red text with a red border means a dangerous action** (usually deletion), so read the body once more before clicking |

![A confirmation dialog for a normal action (blue confirm button)](images/guide/ch05-confirm.png)

![A confirmation dialog for a dangerous action (red confirm button)](images/guide/ch05-confirm-danger.png)

- The following three actions are the same as clicking "Cancel": clicking the "✕" in the top-right corner, pressing **Esc** on the keyboard, and clicking the dark area outside the dialog.
- The action is carried out only when you click the confirm button on the right.

### 5-10. Using the User guide page

Click **User guide** in the sidebar to read this guide right in the app, with no internet connection needed.

![The "User guide" page](images/guide/ch05-guide-page.png)

- **Language**: the guide is shown in the current interface language (Japanese / Chinese / English). To read it in another language, change the interface language in Settings; see [6-2 General](#6-2-general).

- **Contents and pages**: the "Contents" are on the left of the page. The guide is shown one chapter or section at a time, so you never have to scroll through the whole guide.
  - By default the contents list only the chapters. Click a chapter to show its opening and the "In this chapter" list on the right; its sections also unfold in the contents, and a chapter unfolded before folds up when you enter another one. The ▸ / ▾ left of a chapter name only unfolds or folds its sections without changing the page; clicking the name of the chapter that is already open does the same.
  - Click a section to show only that section on the right, with the name of its chapter above it (click it to go back to the chapter). The contents highlight the chapter or section you are on.
  - At the bottom of each page, **Previous** and **Next** turn the pages in the guide's order. Links in the text open the page they point to; the browser's Back button returns to the page you were on.
  - When the browser window is 1000 pixels wide or less, the contents are shown in a box above the text instead (you can scroll inside the box when there is a lot). Links in the text that point to the "Contents" open chapter 1.

  ![The contents on the left: only the current chapter is unfolded, and the section being read is highlighted](images/guide/ch05-guide-toc.png)

  ![In a narrower window the contents appear above the text](images/guide/ch05-guide-toc-narrow.png)

- **Enlarging screenshots**: click any screenshot in the guide to show it enlarged in full screen, with its caption below. There are three ways to close the enlarged image: click anywhere on the screen, click the **Close** button in the top-right corner, or press **Esc**.

- **Links**: links inside the guide (to other chapters) jump within the page; links to external websites open in a new browser tab.
- **Callouts**: the guide has five kinds of colored callout boxes, titled "Note" (blue), "Tip" (green), "Important" (purple), "Warning" (orange-yellow) and "Caution" (red). "Caution" and "Warning" concern data safety or costs, so be sure to read them.

  ![Callout boxes of different colors in the guide](images/guide/ch05-guide-alerts.png)

- If the guide fails to load, the page shows only one line, "Could not load the user guide: (reason)". Reload the page to try again; if it still fails, restart the app.

---

## 6. Settings

The **Settings** page is where you manage all of the app's configuration: language and education, the login accounts and scheduled sync for job sites, Gmail, calendar sync, the AI model, and updates to the app itself. Apart from the language and education you chose during the first-run setup, everything here is optional. Configure a card only when you start using the feature it belongs to.

### 6-1. Opening the Settings page and how saving works

#### Opening the Settings page

1. In the left menu, click **Settings** (the gear icon ⚙, the last item in the menu).

   ![Click "Settings" in the left menu](images/guide/ch06-nav-settings.png)

2. The Settings page appears on the right. The page has no large heading. From top to bottom it contains six cards: "General", "Job sites", "Gmail", "Calendar sync", "AI model", and "System". In each card, the left column shows the item names and the right column shows the matching controls.

   ![The whole Settings page: six cards from top to bottom](images/guide/ch06-settings-overview.png)

Right after the page opens, "Loading…" appears briefly below the "General" card. If the settings cannot be read, an error message "Failed to load: ……" pops up at the bottom right. On the page, only the "Interface language" row in the "General" card can be used, and the area below stays at "Loading…". Check that the app (the black window you started it from) is still running, then refresh the page.

![What the page looks like when the settings cannot be read](images/guide/ch06-settings-load-failed.png)

> [!NOTE]
> - The "System" card appears only when the app can read its version information.
> - When a "↑" mark appears next to "Settings" in the left menu (hovering over it shows "New version available (N updates)"), a new version has been found. A notice box with the same text also appears below the menu, with two buttons: "View and update" and "Later". See the "System" section at the end of this chapter for details.

#### What saves automatically and what needs a button

The Settings page has no single "Save" button. Each item is saved on its own, as follows:

| Type | Items on the page | When it is saved |
|---|---|---|
| Segmented buttons (several options side by side; the selected one is highlighted) | "Interface language", "Education", "AI provider", "Auto-analyze mail and messages", "Auto company research", "Sync with Gmail", "Company labels", "Learn automatically", "Automatic updates" | The moment you click |
| Segmented buttons that need confirmation | "AI output language" | After you click, only when you click **Change** in the confirmation dialog |
| Drop-down lists | "Scheduled sync", "Scheduled fetch", "Undo send", "Model", "Automatic updates", and the calendar's "Sync with", "Live sync" and "Scheduled sync" | The moment you select an option |
| Single-line text boxes | "Account" and "Password" for job sites and Gmail, "Sender name", and DeepSeek's "API Key" | After typing, when you click outside the box (it loses focus) or press Enter |
| Multi-line text boxes | "Signature", "AI writing habits" | After typing, when you click outside the box (pressing Enter only starts a new line and does not save) |
| Need a button click | "Most wanted company" (click **Save** or press Enter), Google Calendar's "Client ID" and "Client secret" (saved when you click **Connect Google Calendar**), iCloud's "Apple ID" and "App-specific password" (saved when you click **Connect iCloud Calendar** or press Enter) | When you click the button |

When saving succeeds, "Saved" pops up at the bottom right of the page and disappears after about 3 seconds. When saving fails, an error message with a red bar on its left pops up at the bottom right (called a "red message" in the rest of this chapter), and the item is not saved (the "Sender name", "Signature", and "AI writing habits" boxes go back to their previously saved content).

![After saving, "Saved" pops up at the bottom right](images/guide/ch06-toast-saved.png)

> [!TIP]
> - If nothing has changed, nothing is saved again and no message appears. Clicking a segmented button that is already selected also does nothing.
> - Clearing "Account", "Password", or "API Key" and leaving the box deletes the saved value.
> - "Interface language" is stored only in the current browser. It takes effect immediately after you switch, and "Saved" does not appear.
> - After the calendar's "Sync with" or "Live sync" is saved, you see its own message instead of "Saved" (see 6-5).
> - All password boxes show dots by default. Click the eye icon on the right of the box (hovering over it for a moment shows the browser's own small tip "Show password" / "Hide password") to switch to plain text. When you leave the Settings page and come back, they go back to dots.

![Click the eye icon to see the password you typed](images/guide/ch06-password-eye.png)

> [!CAUTION]
> The job site passwords, Gmail app password, DeepSeek API Key, Google client secret, and iCloud app-specific password saved here are all stored as-is, without encryption, in `backend/data/offers.db` on this computer. The job site passwords, Gmail app password, DeepSeek API Key, and Google client secret are also shown as-is on the Settings page (click the eye icon to see them). Do not save them on a shared computer, and do not hand the `backend/data/` folder to anyone else.

### 6-2. General

Set the languages, your education, and the "Most wanted company" used to scale scores. The card has four rows from top to bottom: "Interface language", "AI output language", "Education", and "Most wanted company".

![The "General" card](images/guide/ch06-general-card.png)

#### Interface language

- Purpose: the language of the interface text, such as menus, buttons, and messages.
- Options: "日本語", "中文", "English".
- How to use: click one of them. The interface switches immediately, and "Saved" does not appear.
- Note: this choice is remembered only in the current browser. In another browser, or after clearing the browser data, the interface language is first set automatically to the same language as "AI output language" below. You can switch it by hand afterwards.

#### AI output language

- Purpose: the language of the content the AI writes, including AI analysis, company research, AI replies, and so on. It is independent of "Interface language", so you can use the interface in Chinese and have the AI write in Japanese.
- Options: "日本語", "中文", "English". The initial value is the language you chose during the first-run setup.
- Steps:
  1. Click the language you want to switch to (clicking the language that is already selected does nothing).
  2. A confirmation dialog titled "Change AI output language" appears, reading "Change the AI output language to “XX”? New AI analyses, company research, schedule parsing and other AI output will be written in “XX”. Existing results keep their language until they are analyzed again."

     ![The confirmation dialog before changing the AI output language](images/guide/ch06-ai-language-confirm.png)

  3. Click **Change** to confirm. Click **Cancel** (or press Esc, or click outside the dialog) to leave everything unchanged.
  4. After you confirm, "Saved" pops up at the bottom right, and the button for the new language is highlighted.
- What happens next: only AI results generated from now on are affected. Analyses and research reports that already exist keep their original language until you run them again. When "Auto-analyze mail and messages" or "Auto company research" is on, the results of those automatic runs also use the language chosen here.

#### Education

- Purpose: for company research, this decides which tier of the company's published starting salary (shoninkyu, the starting pay for new graduates) is used, and which average it is compared with.
- Options: "Bachelor", "Master", "Doctorate". The initial value is the one you chose during the first-run setup.
- How to use: clicking saves it, and "Saved" pops up.
- Effect of each option:

  | Option | Starting salary tier used in research | Baseline for the salary comparison |
  |---|---|---|
  | Bachelor | The university graduate (大学卒, bachelor's) tier | The new-graduate starting salary average for "大学卒" (university graduates) |
  | Master | The graduate school (大学院卒, master's) tier | The new-graduate starting salary average for "大学院卒" (graduate school graduates) |
  | Doctorate | The graduate school (大学院卒, doctorate) tier; if the company does not list doctorates separately, the master's tier | The new-graduate starting salary average for "大学院卒" (same as Master) |

- Note: changing your education affects only research run afterwards. Existing research reports are not recalculated automatically. To score a company by your new education level, run its research again.

#### Most wanted company

**What it is**

Company research gives each company an overall score from 0 to 100. Once you fill in "Most wanted company", the app treats that company's overall score as 100 and shows the other companies' scores scaled in proportion, so you can see at a glance whether each company ranks above or below your first choice. This item is optional. If you leave it empty, all companies show their raw scores.

**Setting it up**

1. Type the company name in the box to the right of "Most wanted company" (the gray hint in the box reads "Company name: other companies are scored relative to it (it counts as 100)"). Up to 200 characters.

   ![Fill in the most wanted company](images/guide/ch06-benchmark-input.png)

2. Click **Save**, or just press Enter. When the content is the same as what is already saved, the **Save** button is gray and cannot be clicked.
3. "Saved" pops up at the bottom right, and a **View** button appears to the right of the box. What happens next depends on the situation:
   - The company already has a research report: a score block appears immediately to the left of the box, showing "100" in large type, with "grade · raw score" next to it (for example "A · 82"). Scaling takes effect from this moment.

     ![When the most wanted company already has an overall research score, a score block appears on the left](images/guide/ch06-benchmark-scored.png)

   - The company has no research report yet, and "AI model" is already set up: the app immediately starts researching the company automatically. The current progress appears below the box: the stage name (for example "Searching the web", "Fetching pages", "Writing the report"; at the very beginning it is "Investigating…"), and some stages are followed by "completed/total". Research searches the web and takes a few minutes. You can leave this page and do other things in the meantime; the progress is still shown when you come back. If the Settings page is open when it finishes, "Research complete" pops up at the bottom right, the score block appears, and scaling takes effect. If it fails, a red message explains why, and the text below the box turns into red text: "This company has no research total yet. Scores are scaled against it once its research is done."

     ![After saving, research starts automatically and the progress appears below the box](images/guide/ch06-benchmark-running.png)

   - The company has no research report yet, and "AI model" is not set up yet: research does not start automatically, and red text below the box reads "This company has no research total yet. Scores are scaled against it once its research is done." Set up the "AI model" card first, then click **View** to open the benchmark research page and start research by hand (see below).

     ![The red text when there is no overall research score yet](images/guide/ch06-benchmark-pending.png)

4. Click **View** to open this company's research page. (If you have changed the text in the box but not saved it yet, **View** is temporarily hidden.)

> [!IMPORTANT]
> - Write the company name exactly as it appears in the offer list. Research reports are stored by company name: when the names match, the company's offer and "Most wanted company" share the same report, and research also uses the job posting and messages that offer already has. When the names do not match, they are treated as different companies and researched separately.
> - "Most wanted company" does not have to be a company that has already given you an offer. Any company you want to join will do; the app researches it from the company name alone.
> - Research that starts automatically uses AI costs or quota, just like research you start by hand.

**How score scaling works**

- Formula: displayed score = the company's raw overall score × 100 ÷ the most wanted company's raw overall score, rounded to the nearest whole number. Companies better than your first choice go above 100, and worse ones fall below 100.

  Example: if the most wanted company's raw score is 80 and another company's raw score is 60, the other company is shown as 75; a company with a raw score of 88 is shown as 110.
- Where you can see it:
  - The research score column of the offer list shows the scaled score. Hovering over it for a moment shows the browser's own small tip "Raw score XX".
  - In "Company research" on the offer details, the large number is the scaled score, with "grade · raw score" next to it. Hovering over it for a moment shows the small tip "Scaled so that XX (XX) = 100; raw score XX".
  - On the Settings page, the most wanted company itself always shows "100", with its grade and raw score next to it.

  ![After setting it, the research column of the offer list shows scaled scores](images/guide/ch06-benchmark-offers-list.png)

- The grade (S / A / B / C / D) is always judged from the raw score and is not affected by scaling: 90 or above is S, 80 or above is A, 65 or above is B, 50 or above is C, and anything else is D.
- When it takes effect: scaling starts only after the most wanted company has an overall research score. Until then (not researched yet, research failed, or the report was cleared), all companies show their raw scores as usual, and the Settings page shows the red text "This company has no research total yet. Scores are scaled against it once its research is done."
- Scaling changes only the numbers displayed. It does not change any company's research report. If you research the most wanted company again and its raw score changes, the displayed scores of the other companies change with it.

**Changing or removing it**

- Switch to another company: change the box to the new company name and click **Save**. The same rules apply (if the new company has no report and the AI is set up, research starts automatically).
- Stop scaling: clear the box and click **Save**. All companies then show raw scores again, and the **View** button and score block disappear. Existing research reports are not deleted.

#### Benchmark research page

Click **View** in the "Most wanted company" row to open the research page dedicated to your most wanted company (its address is `/settings/benchmark`).

![The benchmark research page](images/guide/ch06-benchmark-page.png)

- **← Settings** at the top left of the page returns to the Settings page. The heading is the company's name.
- The main part of the page is a "Company research" card, used exactly like "Company research" in the offer details: click **Start research** to start researching. When a report exists, the button changes to **Re-run research**, and **Clear research** appears next to it. After research has been run, there is also an **AI log (N)** button for viewing the conversation with the AI. For details, see [10-2 Company research](#10-2-company-research).
- When the company has no report yet, the card reads "No research report yet. Click "Start research" to search the company website, job sites and review sites, then XX summarizes pay, housing, overtime and other employment details and gives scores." (XX is the name of the AI currently in use.)

  ![With no report yet, click "Start research"](images/guide/ch06-benchmark-page-empty.png)

- When the AI is not set up yet, the card reads "DeepSeek API key is not set. Enter it on the Settings page, or set the environment variable DEEPSEEK_API_KEY." or "Not signed in to ChatGPT. Sign in or enter an API key on the Settings page, or pick another AI.", and the **Start research** button cannot be clicked. Go back to the Settings page and finish setting up "AI model" first (the word "Settings" in the text is a clickable link).

  ![Research cannot start while the AI is not set up](images/guide/ch06-benchmark-page-no-ai.png)

- If you open this page directly before setting a most wanted company, the heading shows "Most wanted company" and the page below shows "No most wanted company is set".

> [!WARNING]
> Clicking **Clear research** here opens a confirmation dialog titled "Clear research": "Clear the research report of "XX"? Every offer of the same company shares this report; the AI records are kept." Click **Clear research** to confirm, and "Research cleared" pops up. The company no longer has an overall score, so score scaling stops and all companies show raw scores again until research is run again and completes.

![Confirmation before clearing the most wanted company's research report](images/guide/ch06-benchmark-clear-confirm.png)

### 6-3. Job sites

Save your login accounts for OfferBox and TechOffer, set up scheduled sync, and start a sync by hand from here. The card has two sections, "OfferBox" on top and "TechOffer" below. Both have exactly the same items and do not affect each other.

![The "Job sites" card](images/guide/ch06-sites-card.png)

#### Items

| Item | Description |
|---|---|
| "Account" | The email address you use to log in to the site. After typing, click outside the box or press Enter to save automatically. |
| "Password" | The password you use to log in to the site. It is shown as dots by default; click the eye icon on the right to see it. After typing, click outside the box or press Enter to save automatically. |
| "Scheduled sync" | A drop-down list for choosing the automatic sync interval. The default is "Off". |
| **⟳ Sync now** | To the right of the "Scheduled sync" drop-down list. Click it to start syncing this site right away. |
| "Next run: XX" | When scheduled sync is on, this appears to the right of the button and shows when the next automatic sync is scheduled (date and time). |

The account and password are optional. Whether you fill them in changes how sync works:

- With the account and password filled in: during sync, Chrome runs in the background without showing a window, and the app fills in the login form automatically. If the automatic login does not succeed (for example, because you changed the password), that sync simply ends in failure.
- Without them: you can only sync by hand. Each sync opens a Chrome window, and when the login session has expired, you need to log in yourself in that window. Scheduled sync cannot be used.

![Save the account and password for a job site](images/guide/ch06-sites-login-filled.png)

#### Sync now

1. In the section for the site you want to sync, click **⟳ Sync now** to the right of "Scheduled sync".
2. The button changes to "⟳ Syncing…" with a highlighted border, and the sync runs in the background. Hover over the button to see text describing the current progress (for example "Reading the offer list…").

   ![The button while a sync is running](images/guide/ch06-sites-syncing.png)

3. When no account and password are saved and you need to log in by hand, the sync dialog titled "Sync from XX" pops up automatically once and asks you to log in in the Chrome window that opened; if the login session is still valid, this step passes quickly and the dialog may not appear. When the account and password are saved, Chrome logs in automatically in the background and the dialog does not pop up. You can close the dialog at any time (click **Run in background**) without affecting the sync. While the sync is running, click the "⟳ Syncing…" button again to open the dialog and check the progress.

   ![The sync dialog that pops up automatically when you need to log in by hand](images/guide/ch06-sites-sync-dialog.png)

4. When the sync finishes, the button goes back to "⟳ Sync now", and a result message pops up at the bottom right for about 6 seconds, for example "OfferBox Done: N added, N updated, N read; N new postings, N new messages". If it fails, you see a red message (for example "OfferBox Auto login to OfferBox did not work. Check the account in the settings"). No message appears for a sync you canceled in the dialog.

   ![The result message after a sync finishes](images/guide/ch06-sites-sync-done.png)

For details on logging in, progress, canceling, and so on in the sync dialog, see [7-1 Syncing from a job site (OfferBox / TechOffer)](#7-1-syncing-from-a-job-site-offerbox--techoffer).

> [!NOTE]
> - If the site is being synced elsewhere (for example, a scheduled sync starts running, or you clicked sync in another browser tab), the button on the Settings page also changes to "⟳ Syncing…" within 20 seconds at most and follows its progress, and the result message pops up when it finishes as well.
> - You cannot start a sync while the app is sending an on-site message through the same site. Clicking the button shows the red message "A sync is already running". Just try again a little later.

#### Scheduled sync

Have the app sync automatically at regular intervals, without clicking the button yourself.

1. First save the login information for this site in "Account" and "Password" (required; see the note below for why).
2. Choose an interval in the "Scheduled sync" drop-down list. Available values:
   - "Off" (default)
   - "Every 30 min"
   - "Every 1 h"
   - "Every 2 h"
   - "Every 3 h"
   - "Every 6 h"
   - "Every 12 h"
   - "Every 24 h"

3. "Saved" pops up at the bottom right, and "Next run: XX" appears to the right of the **⟳ Sync now** button.

   ![After turning on scheduled sync, the next run time is shown](images/guide/ch06-sites-schedule-on.png)

4. When the time comes, the app syncs automatically in the background. No Chrome window opens, and the Settings page does not need to be open. The results go straight into the offer list. While the Settings page is open, the "⟳ Sync now" button changes to "⟳ Syncing…" within 20 seconds at most, and a result message pops up at the bottom right when it finishes; the "Next run" time refreshes automatically every 30 seconds.
5. When a scheduled sync does not succeed (for example, the automatic login fails), red text "The sync at (time) did not succeed: (reason)" appears below this section, also refreshed automatically every 30 seconds. After dealing with the reason (for example, entering the password again), you can click **⟳ Sync now** once to check.

   ![Red text when a scheduled sync fails](images/guide/ch06-sites-schedule-error.png)

Rules and notes:

- The first run happens one interval after you choose the interval. For example, if you choose "Every 1 h" at 10:00, the first automatic sync runs at around 11:00. When you change the interval, timing starts again from the moment of the change.
- The app checks for due tasks about every 30 seconds, so the actual start may be a few dozen seconds later than "Next run".
- If the site is already syncing when the time comes (for example, you just clicked sync by hand), that run counts as done and is not repeated.
- Choosing "Off" cancels scheduled sync, and "Next run" disappears.
- Scheduled sync runs only while the app is running. Syncs missed while the app was closed or the computer was asleep are not made up one by one. After the app restarts, if the scheduled time has already passed, it runs once to catch up within about 30 seconds and then starts timing the interval again.

> [!IMPORTANT]
> Scheduled sync runs in the background, with no window for you to log in by hand, so you must save the account and password first. If scheduled sync is on but no account and password are saved, a line appears below the drop-down list: "No account and password are saved for XX, so the scheduled sync will not run (it runs in the background, where nobody can log in by hand)." If you see this message, fill in the account and password first.

![The message shown when scheduled sync is turned on without a saved account and password](images/guide/ch06-sites-schedule-nologin.png)

> [!TIP]
> The reason a scheduled sync failed is shown in the red text mentioned above. More detailed error records are in `backend/data/offerbox_sync.log` or `backend/data/techoffer_sync.log` (rewritten on every sync).

### 6-4. Gmail

Connect your Gmail so the app can read the mail in your inbox and sort it by company. Once connected, you can also reply to and forward mail from within the app. This card also contains the settings for sending (sender name, signature, undo send), status sync with Gmail, AI writing habits, and scheduled fetch.

The **Test connection** button is at the top right of the card. From top to bottom, the card contains: "Account", "Password", "Sender name", "Signature", "Undo send", "Sync with Gmail", "Company labels", "AI writing habits", "Learn automatically" (with a **Learn now** button on the right), the expandable and collapsible "How to get an app password" explanation, and "Scheduled fetch".

![The "Gmail" card (not set up yet)](images/guide/ch06-gmail-card.png)

#### Preparation: create an app password

The app does not use your Google account password. Instead it uses an "app password" provided by Google (a 16-character password used only by this app, which you can revoke in your Google account at any time).

1. Open [Google Account → Security](https://myaccount.google.com/security) and turn on "2-Step Verification". Accounts without 2-Step Verification cannot create app passwords.

2. Open the [App passwords](https://myaccount.google.com/apppasswords) page (you can also search for "App passwords" in your Google account page) and create a new one with any name.

3. Note down the 16-character password shown on the page. Google shows it in four groups. It is fine to paste it with the spaces; the app removes the spaces automatically when logging in to Gmail.

These two links are also in the card: expand "How to get an app password" to find the two links **Turn on 2-Step Verification (Google Account · Security) ↗** and **Create an app password ↗**, which open in a new tab. When you open the Settings page and Gmail is not set up yet (no account and password saved), this explanation is expanded; once it is set up, it is collapsed. Click the heading to expand or collapse it.

#### Connecting

1. Enter your Gmail address in "Account", then click outside the box or press Enter. "Saved" pops up.
2. Enter the app password you created above in "Password" (not your Google account password), then click outside the box or press Enter. "Saved" pops up.

   ![Enter the Gmail address and app password](images/guide/ch06-gmail-login-filled.png)

3. Click **Test connection** at the top right of the card. This button can be clicked only after both the account and password are saved. During the test, the button shows "Connecting…".
4. Check the result that pops up at the bottom right:

   | Message you see | Meaning and what to do |
   |---|---|
   | "Connected. Mail can be read" | Setup is complete. |
   | Red message "Could not log in to Gmail: check the address and the app password (2-Step Verification must be on; this is not your Google account password)" | The address or password is wrong. Make sure you entered the app password, fill it in again, and test again. |
   | Red message "Cannot reach Gmail: ……" | The network cannot reach Gmail. Check your network and try again. If it still does not work, make sure IMAP is enabled in your Gmail settings. |

   ![Connection test succeeded](images/guide/ch06-gmail-test-ok.png)

   ![Connection test failed (wrong password)](images/guide/ch06-gmail-test-failed.png)

5. After the connection succeeds, go to the "Mail" page in the left menu for the first fetch. See [11-2 Fetching mail](#11-2-fetching-mail).

> [!NOTE]
> The explanation in the card also says so: when "Sync with Gmail" is on (it is on by default), marking mail as read, archiving and deleting on the Mail page are written back to Gmail (deleted mail goes to the Gmail trash); when "Company labels" is on, mail assigned to a company also gets a label named after the company in Gmail; with sync off, these actions change only the local copy and leave Gmail alone. Mail you send from the app is also sent through the same Gmail account. If you want the app to leave the mail already in Gmail completely untouched, set "Sync with Gmail" to "Off".

#### Sender name

- Purpose: the sender name recipients see on mail sent from the app (shown in the form `Name <your-address@gmail.com>`).
- Default: empty. When empty, the name (氏名) filled in on your entry sheet (ES) is used.
- Limit: up to 100 characters.
- Saving: after typing, click outside the box or press Enter.

#### Signature

- Purpose: when you write a new mail or a reply in the app, this signature is added below the body in advance. As with Gmail's own signature, the body and the signature are separated by a "-- " line.
- Default: empty (no signature).
- Limit: up to 5,000 characters. It can span multiple lines.
- Saving: after typing, click outside the box (pressing Enter here starts a new line).

![Sender name, signature, and undo send](images/guide/ch06-gmail-sender-signature.png)

#### Undo send

- Purpose: after you click send now in the app, the mail is not sent immediately. It waits a few seconds first, during which you can still take it back.
- Options: "Off", "Can be undone for 5 s", "Can be undone for 10 s", "Can be undone for 20 s", "Can be undone for 30 s". The default is "Can be undone for 5 s".
- Saving: selecting an option saves it.
- Note: this applies only to sending now. Mail scheduled to be sent at a later time does not go through this wait. For how to send and undo, see [11-7 Replying, forwarding and composing](#11-7-replying-forwarding-and-composing).

#### Sync with Gmail

- Purpose: keeps the app's "Mail" page and Gmail consistent, as if they were the same mailbox.
- Options: "Off", "On". The default is "On". It only actually works once the Gmail account and password are saved.
- When on:
  - Read / unread and archived states sync both ways: changes made in the app are written to Gmail, and changes made in Gmail are brought back into the app at the next mail fetch (if the same mail was changed on both sides, the change made in the app wins).
  - When you delete mail in the app, that mail is moved to the trash in Gmail.
  - After you make a change in the app, the app tries to write it to Gmail right away. It also checks about every 5 minutes for changes that have not been written yet.
- When off: both directions stop, and the mail in the app and in Gmail stays as it is.
- When sync fails: red text appears below "Company labels": "Syncing to Gmail failed at XX: …… (it is tried again by itself)", where XX is the time of the failure. The app retries automatically after about 1 minute, so you do not need to do anything; the Settings page refreshes this red text automatically every 30 seconds, and it disappears by itself once a retry succeeds. If it keeps failing, the app password has usually become invalid or there is no network; click **Test connection** to check.

![“Sync with Gmail” and “Company labels”](images/guide/ch06-gmail-sync-labels.png)

![The red text when syncing to Gmail fails](images/guide/ch06-gmail-sync-error.png)

#### Company labels

- Purpose: after a mail is assigned to a company, a label named after the company is added to the mail in Gmail, so you can also view mail by company in Gmail.
- Options: "Off", "On". The default is "On".
- Rules: when a mail is reassigned to another company, or a company is renamed, the label changes accordingly. When a mail is unassigned, the label is removed. `/` and `\` in company names are replaced with the full-width "／".
- When off: no labels are added or changed anymore, and labels already added in Gmail stay as they are.
- Limit: when "Sync with Gmail" is "Off", this item is grayed out and cannot be used, and labels no longer change.

#### AI writing habits

Let the AI learn how you usually write mail and on-site messages, so that it follows these habits when it drafts replies for you.

- The "AI writing habits" box: contains the rules the AI has summarized, one per line (for example, how to open with a greeting, how to write dates, how many lines the body has). You can edit, delete, or add a few rules of your own directly; clicking outside the box saves them. Up to 8,000 characters. Each learning run replaces the content of the box with the newly summarized rules. When learning, the app passes the existing rules to the AI as well and asks it to keep the entries you edited or added by hand, unless the new material clearly contradicts them (this is up to the AI, and keeping them word for word is not guaranteed). If you clear this box, the AI uses no habits when drafting; but while "Learn automatically" is on, new rules may be learned automatically later.
- "Learn automatically": "Off", "On"; the default is "On". When on, the app checks after each mail fetch finishes and after each AI-drafted reply is sent, and learns automatically if either of the following is true:
  - There are no rules yet, and there is already material to learn from (at least 1 mail sent with AI reply, or at least 3 mails you sent yourself have been fetched);
  - 3 more mails have been sent with AI reply since the last learning run.
- The **Learn now** button (to the right of "Learn automatically"): learns once right away from all of the existing material. While learning, the button shows "Learning…" and cannot be clicked. When finished, "Writing habits updated" pops up at the bottom right, and the rules in the box are updated.

![AI writing habits: you can edit the learned rules directly](images/guide/ch06-mail-style.png)

The learning material includes:

- Mail and messages you sent with AI reply: the AI's draft, the changes you asked the AI to make, and the version finally sent (the last 12). What you deleted, added, or replaced is treated as your preference.
- Mail you wrote yourself (the last 12, from Gmail's "Sent") and on-site messages (the last 8).

When learning does not succeed, red text "The last learning run failed: ……" appears below the "Learn automatically" row. Common reasons:

| Reason in the red text | What to do |
|---|---|
| "Nothing to learn from yet: fetch mail once (Gmail’s Sent folder is read too), or send a few AI replies" | First fetch mail once on the "Mail" page, or send a few mails with the AI reply feature. |
| "The AI found no habits to note. Please try again later" | Click **Learn now** again after a while. |
| AI-related errors such as "DeepSeek API key is not set. ……" or "Not signed in to ChatGPT. ……" | Set up the "AI model" card first. |
| "Learning failed: ……" | Some other unexpected error. Click **Learn now** again later. |

![The red text when learning does not succeed](images/guide/ch06-mail-style-failed.png)

> [!NOTE]
> Each learning run calls the AI once and summarizes up to 15 rules, using a small amount of AI cost or quota. If you do not want this to happen automatically, set "Learn automatically" to "Off" and click **Learn now** by hand when needed.

#### Scheduled fetch

Have the app fetch new mail automatically at regular intervals.

1. Make sure "Account" and "Password" are saved, and that you have already fetched mail once by hand on the "Mail" page.
2. Choose an interval in the "Scheduled fetch" drop-down list at the bottom of the card: "Off" (default), "Every 30 min", "Every 1 h", "Every 2 h", "Every 3 h", "Every 6 h", "Every 12 h", "Every 24 h".
3. "Saved" pops up at the bottom right, and "Next run: XX" appears to the right of the drop-down list.

   ![Turn on scheduled fetch for mail](images/guide/ch06-gmail-schedule-on.png)

Rules and notes:

- Scheduled fetch reads only mail received since the last fetch. It is the same as clicking "Fetch new mail" on the "Mail" page automatically.
- Timing works the same way as scheduled sync for job sites: the first run happens one interval after you choose the interval; it runs only while the app is running; and if the scheduled time has already passed when the app restarts, it runs once to catch up within about 30 seconds.
- Messages that may appear below the drop-down list:

  | Message | Meaning and what to do |
  |---|---|
  | "No Gmail account and app password is saved, so the scheduled fetch will not run." | Scheduled fetch is on but no login information is saved. Fill in "Account" and "Password" first. |
  | "No mail has been fetched yet: fetch once by hand on the Mail page first, then the scheduled fetch starts." | Scheduled fetch is on but the first fetch has not been done yet. The first fetch needs to read the whole inbox and must be done by hand. Finish the first fetch on the "Mail" page; see [11-2 Fetching mail](#11-2-fetching-mail). |
  | Red text "Fetching mail failed at XX: ……. Sending mail uses the same login; once fixed, click Test connection to check" | The latest mail fetch failed (both manual and scheduled fetches are recorded, and it is shown even when scheduled fetch is off). XX at the start is the time of the failure. Fix the account, password, or network according to the reason, then click **Test connection**. The red text disappears when the test succeeds; it also disappears after the next successful fetch. |

  ![Messages shown when scheduled fetch is on but a prerequisite is missing](images/guide/ch06-gmail-schedule-notes.png)

### 6-5. Calendar sync

Sync the app's schedules (interviews, information sessions, deadlines, and so on) both ways with Google Calendar or Apple Calendar (iCloud). You can connect just one of them or both at the same time; they do not affect each other. The card has "Google Calendar" on top and "Apple Calendar (iCloud)" below.

![The "Calendar sync" card (neither calendar connected)](images/guide/ch06-calendar-card.png)

#### Connecting Google Calendar

**Preparation: create an OAuth client**

For Google Calendar, you need to create an "OAuth client" with your own Google account to get a "Client ID" and "Client secret". You only need to do this once. You can also find this explanation in the card by expanding "How to get an OAuth client" (collapsed by default), where there are two links: **Google Cloud credentials ↗** and **Enable the Calendar API ↗**.

1. Open the [credentials page of the Google Cloud console](https://console.cloud.google.com/apis/credentials) and create a new project (any name).

2. Open the [Enable the Calendar API](https://console.cloud.google.com/apis/library/calendar-json.googleapis.com) page and enable the Google Calendar API for this project.

3. On the "OAuth consent screen", choose "External" as the user type, and add your own Google account to "Test users".

4. Go back to "Credentials" → "Create credentials" → "OAuth client ID", choose "Desktop app" as the application type, and create it.

5. Note down the generated client ID (in the form `xxxx.apps.googleusercontent.com`) and client secret.

**Connecting in the app**

1. Make sure the browser's address bar shows that you opened this app with `localhost` or `127.0.0.1` (for example <http://localhost:10010>). After authorization, Google redirects back to this address, so the redirect fails if you opened the app at another address.
2. Paste the two values you got above into "Client ID" and "Client secret" (the gray hint in the "Client ID" box is `xxxx.apps.googleusercontent.com`). These two items are not saved yet at this point.

   ![Enter the client ID and client secret](images/guide/ch06-google-client-filled.png)

3. Click **Connect Google Calendar** (this button cannot be clicked while "Client ID" is empty). The two values are saved at this moment.
4. The browser opens a new tab showing Google's authorization page. On the Settings page, "Finish the authorization on the Google page that opened…" appears to the right of the button.

   ![Waiting for authorization to finish on the Google page](images/guide/ch06-google-waiting.png)

5. On the Google page, choose your account and allow the app to access your calendar.

6. After authorization, that tab shows a one-line message in Chinese, English, and Japanese, starting with "✓ 已连接 Google 日历，可以关闭此窗口" (in English: "Google Calendar connected, you can close this window"), and closes automatically after about 3 seconds.

7. Back on the Settings page, "Connected" pops up at the bottom right within a few seconds, and the section changes to its connected look (see "Settings after connecting" below). By default, your primary calendar is used for syncing.

   ![Google Calendar after connecting successfully](images/guide/ch06-google-connected.png)

Things you may run into:

| What happens | What to do |
|---|---|
| The red message "The browser blocked the pop-up; allow it and try again" pops up | Allow pop-ups for this page on the right side of the browser's address bar, then click **Connect Google Calendar** again. |
| The authorization tab shows a message starting with "✗ Google 授权未完成" (in English: "Authorization was not completed") | The authorization was canceled, or the authorization page was open for more than 15 minutes and expired. Go back to the Settings page and click **Connect Google Calendar** again. |
| The authorization tab shows "✗ 连接 Google 日历失败 · Could not connect Google Calendar · …", with the specific reason in small text on the line below | An error occurred while exchanging the authorization, usually because of a wrong client secret or a network problem. Check "Client secret" and connect again. |
| After authorization, you are redirected to a page that cannot be opened | You did not open the app with `localhost` or `127.0.0.1`. Open the app at one of these two addresses and connect again. |
| "Finish the authorization on the Google page that opened…" disappeared, but the section did not change to connected | The Settings page waits for at most 5 minutes. If you finished the authorization after that, refresh the Settings page to see the connected state. |
#### Connecting Apple Calendar (iCloud)

**Preparation: generate an app-specific password**

1. Open the [Apple Account](https://account.apple.com/account/manage) website and sign in (in the card, expand "How to get an app-specific password"; the **Apple Account ↗** link there is the same link).

2. Go to "Sign-In and Security" → "App-Specific Passwords" and generate a new password. Your account must already have two-factor authentication turned on.

3. Note down the password shown, in the format `xxxx-xxxx-xxxx-xxxx`.

**Connecting in the app**

1. Enter your Apple ID (email address) in "Apple ID".
2. Enter the password you generated above in "App-specific password" (not your Apple ID sign-in password; the gray hint in the box is `xxxx-xxxx-xxxx-xxxx`).

   ![Enter the Apple ID and app-specific password](images/guide/ch06-icloud-filled.png)

3. Click **Connect iCloud Calendar**, or press Enter. The button can be clicked only after both items are filled in. While connecting, the button shows "Connecting…".
4. On success, "Connected" pops up at the bottom right, the section changes to its connected look, and the first calendar in the account is automatically selected for syncing.

   ![iCloud Calendar after connecting successfully](images/guide/ch06-icloud-connected.png)

Red messages on failure:

| Message | What to do |
|---|---|
| "Calendar sign-in failed: check the account and app-specific password, or connect again" | The Apple ID or app-specific password is wrong. Make sure you entered the app-specific password and try again. |
| "Calendar request failed: ……" | A problem with the network or the iCloud service. Try again later. |

![iCloud connection failed (wrong password)](images/guide/ch06-icloud-failed.png)

#### Settings after connecting

After connecting, the section no longer shows the input boxes. Instead it shows the following five rows (the same for Google and iCloud): "Account", "Sync with", "Sync now", "Live sync", and "Scheduled sync".

**Account and disconnecting**

The "Account" row shows the connected account, with a **Disconnect** button on the right.

To disconnect:

1. Click **Disconnect**.
2. A confirmation dialog appears: "Disconnect XX? The events in the calendar and the schedules in this app both stay; they just stop syncing." (XX is "Google Calendar" or "Apple Calendar (iCloud)".)

   ![The confirmation dialog before disconnecting a calendar](images/guide/ch06-calendar-disconnect-confirm.png)

3. Click **Disconnect** to confirm. "Disconnected" pops up at the bottom right, and the section goes back to the input boxes shown when not connected.

After disconnecting:

- Neither the events in the calendar nor the schedules in the app are deleted; they just stop syncing with each other.
- Google: the client ID and client secret remain in the input boxes. To connect again, just click **Connect Google Calendar** and authorize once more.
- iCloud: the Apple ID remains, but you need to enter the app-specific password again.
- The "Live sync" choice is kept. The calendar you chose to sync with is not kept; after reconnecting, it goes back to the default (the primary calendar for Google, the first calendar for iCloud).

**Sync with (choosing a calendar)**

The "Sync with" drop-down list decides which calendar the app's schedules are written to.

- Choose an existing calendar: just select it in the drop-down list. For Google, only calendars you can write to are listed. If you have not chosen one yet, the drop-down list shows "Pick a calendar".
- Create a new dedicated calendar:
  1. Click **+ New calendar** to the right of the drop-down list.
  2. The drop-down list turns into a text box, prefilled with "Job hunting" (you can change it to another name, up to 100 characters; when cleared, the gray hint is "Name of the new calendar").

     ![Create a new dedicated calendar](images/guide/ch06-calendar-new.png)

  3. Click **Create** or press Enter ("Creating…" is shown while it is being created). To give up, click **Cancel** or press Esc.
  4. On success, "Created the calendar "XX" and set it as the one to sync with" pops up at the bottom right, and the new calendar automatically becomes the one to sync with.
- After you choose a calendar in the drop-down list, a message pops up at the bottom right:
  - When you choose a calendar for the first time, or the previous calendar has never been synced: "Calendar set: the next sync writes the schedules into it".
  - When you switch from a calendar that has already been synced to another one: "Calendar switched: the next sync writes the schedules into the new calendar; events already in the old one stay there". After switching calendars, "Last synced" goes back to "Not synced yet", and the previous sync result below the button is no longer shown; at the next sync the app's schedules are written into the new calendar again. Events the app wrote to the old calendar are not deleted; clean them up yourself in your calendar app if needed.

> [!TIP]
> We recommend creating a dedicated calendar (for example the default "Job hunting") for syncing. That way your job hunting schedules are kept separate from your personal ones, and you can show or hide them separately in your calendar app.

**Sync now**

- Click **Sync now** to run a two-way sync right away. While syncing, the button shows "Syncing…" and cannot be clicked. The button cannot be clicked if no calendar has been chosen yet.
- "Last synced: XX" is shown to the right of the button. If it has never synced (or the calendar was just switched), it shows "Not synced yet".
- When the sync finishes, a result message pops up at the bottom right, and a line with the latest result also stays below the button (this line disappears after the app restarts):

  | Result text | Meaning |
  |---|---|
  | "Done: calendar N created, N updated, N deleted; app N imported, N updated, N deleted; N conflicts" | The sync succeeded. The first half is what was written to the calendar, and the second half is what was brought back from the calendar into the app. "Conflicts" is the number of schedules changed on both sides (the newer change wins). |
  | Red text "Not synced: this calendar is not connected" | The connection is no longer valid. Connect again. |
  | Red text "Not synced: pick the calendar to sync with first" | Choose a calendar in "Sync with" first. |
  | Red text "Sync failed: the calendar refused the sign-in, please connect again" | The authorization was revoked or the password is no longer valid. Click **Disconnect** and connect again. |
  | Red text "Sync failed: ……" | Other errors (usually network problems). Click **Sync now** again later. |

  ![The result after a calendar sync finishes](images/guide/ch06-calendar-sync-done.png)

**Schedules deleted here because their event was deleted in the calendar**

When you delete an event in the synced calendar, the next sync also deletes the matching schedule in the app, and it cannot be restored. So that you know what was deleted, once a sync has deleted schedules, a collapsible list appears below "Sync now", titled "Schedules deleted here because their event was deleted in the calendar (latest N)":

1. Click the title to expand or collapse it. When the latest sync deleted schedules, the list expands automatically.
2. When expanded, it starts with an explanation: "When an event is deleted in the synced calendar, the next sync deletes its schedule in this app too, and it cannot be restored. The latest ones are listed here so you can add them again if needed."
3. Below it, each line is one deleted schedule: "date and time company · title", ending with "deleted (time)". Up to the latest 20 are kept.
4. To bring back a schedule deleted by mistake, add it again based on what is listed here, on the Calendar page or on the "Schedule" tab of the offer detail page.

![The list of schedules removed by sync](images/guide/ch06-calendar-deleted-list.png)

**Live sync**

- Options: "On", "Off". The default is "Off".
- When turned on ("Live sync on" pops up at the bottom right): after you add, change, or delete a schedule in the app, a sync runs automatically about 3 seconds later, so you no longer need to click "Sync now". If you make several changes in a row, they are combined into one sync 3 seconds after the last change. If there are more changes while a sync is running, another sync runs after this one finishes.
- When turned off ("Live sync off" pops up at the bottom right): syncing happens only when you click **Sync now**.

![Turn on live sync](images/guide/ch06-calendar-realtime.png)

> [!IMPORTANT]
> "Live sync" is triggered by schedule changes in the app. Changes you make directly in Google Calendar or Apple Calendar do not appear in the app right away; they are brought back only at the next sync (when you click **Sync now**, when you change any schedule in the app with live sync on, or when the "Scheduled sync" below comes due).

**Scheduled sync**

To bring changes made in the calendar back into the app regularly, use "Scheduled sync" below "Live sync":

1. In the "Scheduled sync" drop-down list, choose an interval: "Off" (default), "Every 30 min", "Every 1 h", "Every 2 h", "Every 3 h", "Every 6 h", "Every 12 h", "Every 24 h".
2. "Saved" pops up at the bottom right, and "Next run: XX" appears to the right of the drop-down list.
3. When the time comes, the app runs the same two-way sync as "Sync now" automatically in the background.

![Scheduled sync for the calendar](images/guide/ch06-calendar-schedule.png)

The timing works the same as scheduled sync for job sites: after you choose an interval, the first run comes one interval later; it runs only while the app is running; and if the scheduled time has already passed when the app restarts, a catch-up run happens within about 30 seconds. Choose "Off" to cancel.

#### What is synced

Each sync covers schedules and events in the period from 30 days ago to 365 days ahead. When the app's schedules are written to the calendar, the title includes the company name ("Company name · schedule title"; if the title already contains the company name, it is not repeated). Events in the calendar whose titles contain the company name of an offer are imported as schedules of that offer. Recurring events and other events without a company name in the title are neither imported nor changed. For more detailed sync rules and how to use the Calendar page, see [12-5 Behavior after syncing with an external calendar](#12-5-behavior-after-syncing-with-an-external-calendar).

### 6-6. AI model

All AI features in the app (company research, AI analysis of messages and mail, AI reply, generating questions to ask in interviews, learning writing habits, and so on) use the AI configured here. There are two choices:

| AI provider | How you authenticate | Cost |
|---|---|---|
| DeepSeek | Create an API Key on the DeepSeek Open Platform and enter it in the app | DeepSeek charges your account balance based on usage. You usually need to top up first (see the DeepSeek website for amounts and prices) |
| ChatGPT | Click a button and sign in with your own ChatGPT account in the browser | Uses the quota included in that ChatGPT account's plan (see OpenAI's terms for which plans can be used and how much quota they include) |

Only one of them is used at a time, and you can switch at any time. You can set up both; each keeps its own model choice when you switch.

![The "AI model" card (not set up yet)](images/guide/ch06-ai-card-unconfigured.png)

The **Test** button is at the top right of the card. From top to bottom, the card contains: "Test result" (appears only after a test), "AI provider", "Model" (with **Refresh list** on the right), "Auto-analyze mail and messages", "Auto company research", and finally the authentication section for the currently selected AI ("API Key" under "DeepSeek", or "Account" under "ChatGPT").

#### Using DeepSeek

**Preparation: create an API Key**

1. Open the [DeepSeek Open Platform](https://platform.deepseek.com/), register, and sign in.

2. Top up your account. DeepSeek charges by usage, and calls fail when your balance is insufficient. For specific prices and the minimum top-up amount, see the information on the DeepSeek website at the time.

3. Create an API Key on the platform's API Keys page and copy it (it starts with `sk-`).

**Setting it up in the app**

1. In "AI provider", make sure **DeepSeek** is selected (it is the default).
2. Paste the key into "API Key" in the "DeepSeek" section at the bottom of the card (the gray hint in the box is `sk-...`).
3. Click outside the box or press Enter, and "Saved" pops up at the bottom right. The red text "This AI is not set up yet: sign in or enter an API key below" below "AI provider" disappears, the "Model" drop-down list automatically loads the available models, and the **Test** button at the top right becomes clickable.

   ![After entering the DeepSeek API Key](images/guide/ch06-deepseek-configured.png)

4. Choose a "Model" (see "Choosing a model" below), then click **Test** to check (see "Test" below).

Additional notes:

- When DeepSeek is selected, the web search for company research is also done by calling DeepSeek's search API with this API Key, so it also fails when your balance is insufficient.
- Clearing "API Key" and leaving the box deletes the saved key.
- If "(from the DEEPSEEK_API_KEY environment variable, which takes precedence over this setting)" appears below "API Key", that environment variable is set in the environment the app was started from. The app actually uses the key from the environment variable, and what you enter here has no effect. Most users will not run into this.

#### Using ChatGPT

**Signing in**

1. In "AI provider", click **ChatGPT**, and "Saved" pops up at the bottom right. The bottom of the card changes to the "ChatGPT" section, which contains only an "Account" row.

   ![ChatGPT selected but not signed in yet](images/guide/ch06-chatgpt-not-logged-in.png)

2. Click **Sign in with ChatGPT** to the right of "Account".
3. The browser opens a new tab showing OpenAI's sign-in page. On the Settings page, the button changes to "Waiting for sign-in…" and can no longer be clicked.

   ![Waiting for sign-in to finish on the sign-in page](images/guide/ch06-chatgpt-waiting.png)

4. On the sign-in page, sign in with your own ChatGPT account and agree to the authorization.

5. After signing in, that tab shows a one-line message in Chinese, English, and Japanese, starting with "✓ 已登录 ChatGPT，可以关闭此窗口" (in English: "Signed in to ChatGPT, you can close this window"), and closes automatically after about 3 seconds.

6. Back on the Settings page, "Signed in" pops up at the bottom right within a few seconds. The "Account" row shows your account email and plan name (for example "xxx@example.com · plus"), with **Sign out** on the right, and the "Model" drop-down list automatically loads the available models.

   ![ChatGPT after signing in successfully](images/guide/ch06-chatgpt-logged-in.png)

> [!NOTE]
> - Sign-in goes through OpenAI's web sign-in. Your account and password are entered only on OpenAI's page and never pass through the app; this computer stores only the credentials obtained after signing in.
> - After sign-in, the browser has to redirect back to port 1455 (or 1457) on this computer's `127.0.0.1`, so you must sign in using a browser on the same computer that runs this app.

Things you may run into:

| What happens | What to do |
|---|---|
| Red message "The browser blocked the pop-up; allow it and try again" | Allow pop-ups for this page, then click **Sign in with ChatGPT** again. |
| The red message "Cannot start the ChatGPT sign-in: local ports 1455 / 1457 are in use (is a Codex sign-in still open?). Close it and try again" | Sign-in needs port 1455 or 1457 on this computer, and both are in use. Close other programs that are waiting for a sign-in (for example, a Codex sign-in page) and try again. |
| The sign-in tab shows a message starting with "✗ ChatGPT 登录未完成" (in English: "Sign-in was not completed"; this page does not close automatically), and the red message "ChatGPT sign-in failed: ……" pops up on the Settings page | Sign-in was canceled, an error occurred along the way, or the sign-in page was open for more than 15 minutes and expired. Close that tab and click **Sign in with ChatGPT** again. |
| The button changes from "Waiting for sign-in…" back to "Sign in with ChatGPT", but sign-in did not succeed | The Settings page waits for at most 10 minutes. Click **Sign in with ChatGPT** again and finish signing in on the page that opens as quickly as possible. If you actually did sign in successfully, refresh the Settings page to see the account. |

![The message shown when the ports used for sign-in are in use](images/guide/ch06-chatgpt-login-failed.png)

**Signing out**

1. Click **Sign out** to the right of the account.
2. A confirmation dialog appears: "Sign out of ChatGPT? You will need to sign in again to use it."

   ![The confirmation dialog before signing out of ChatGPT](images/guide/ch06-chatgpt-logout-confirm.png)

3. Click **Sign out** to confirm. The app deletes the saved sign-in information, "Signed out" appears at the bottom right, the "Account" row goes back to the **Sign in with ChatGPT** button, and the red text "This AI is not set up yet: sign in or enter an API key below" appears below "AI provider" again.

> [!NOTE]
> The sign-in state is stored on this computer, and the app renews it automatically when needed, so you normally do not need to sign in again. If renewing fails, an AI feature will say "The ChatGPT sign-in has expired. Sign in again on the Settings page.", and at the same time the app forgets the expired sign-in: come back to the Settings page, where the "Account" row has already gone back to the **Sign in with ChatGPT** button, and click it to sign in again.

#### Switching the AI provider

- Click the other option in "AI provider". It is saved immediately and "Saved" pops up. From then on, all AI features use the newly selected AI.
- After switching, the "Model" list reloads, the previous "Test result" is cleared, and the authentication section at the bottom of the card changes to the newly selected one.
- When the selected AI is not set up yet (no key entered for DeepSeek, not signed in to ChatGPT), red text "This AI is not set up yet: sign in or enter an API key below" appears below, the **Test** button at the top right cannot be clicked, and AI features throughout the app cannot be used.

#### Choosing a model

- The "Model" drop-down list shows the models the current AI account can use. Selecting one saves it, and "Saved" pops up. DeepSeek and ChatGPT each remember their own model choice.
- Defaults: `deepseek-chat` for DeepSeek, `gpt-6.1-terra` for ChatGPT.
- The model list is fetched live from the AI provider, so you need to enter the API Key or finish signing in first; while the AI is not set up, opening the Settings page does not fetch the list automatically. If the list does not appear, or you want to see whether there are new models, click **Refresh list** on the right. (If you are signed in to ChatGPT but it cannot be reached at the moment, a model list built into the app is shown.)
- If fetching the list fails, the reason is shown in red text below the drop-down list, and the drop-down list then contains only the currently saved model. Common red text:

  | Red text | What to do |
  |---|---|
  | "DeepSeek API key is not set. Enter it on the Settings page, or set the DEEPSEEK_API_KEY environment variable." | Enter the API Key below. |
  | "DeepSeek returned 401: ……" and similar | Usually the API Key is wrong or no longer valid. Enter it again. |
  | "Cannot reach DeepSeek: ……" | A network problem. Check your network, then click **Refresh list**. |
  | "Not signed in to ChatGPT. Sign in on the Settings page, or pick another AI." | Sign in to ChatGPT below. |
  | "The ChatGPT sign-in has expired. Sign in again on the Settings page." | Click **Sign in with ChatGPT** below to sign in again. |

  ![The red text when fetching the model list fails](images/guide/ch06-ai-model-error.png)

#### Test

After setting things up, use **Test** to make sure the AI actually works.

1. Click **Test** at the top right of the card. The button changes to "Testing…", and the previous "Test result" is cleared first. A test usually takes from a few seconds to a few dozen seconds.
2. Using the currently selected AI and model, the app does two things at once: sends one line of chat, and runs one web search (always searching for "トヨタ自動車 新卒 初任給").
3. When finished, a message pops up at the bottom right, and a "Test result" row appears at the top of the card:
   - The first line is the AI name and model name, for example "DeepSeek · deepseek-chat".
   - "✓ Chat (N s):" is followed by the one-line reply from the AI (written in the "AI output language").
   - "✓ Web search (N s):" is followed by "N results for "トヨタ自動車 新卒 初任給"", and below it up to 3 links to web pages found (each title followed by "↗"), which you can click to open.
   - Items that failed start with "✗", are shown in red, and are followed by the reason for the failure.

   ![Test passed](images/guide/ch06-ai-test-ok.png)

| Message that pops up | Meaning |
|---|---|
| "Test passed: chat and web search both work" | Both items are ✓. Setup is complete. |
| Red "Test failed; see "Test result" for details" | At least one item is ✗. Follow the reason shown in "Test result". |

![Test failed](images/guide/ch06-ai-test-failed.png)

Common reasons for failure:

| Text in "Test result" | What to do |
|---|---|
| "DeepSeek returned 401: ……" | Usually the API Key is wrong. Enter it again. |
| "DeepSeek returned 402: ……" | Usually the account balance is insufficient. Top up on the DeepSeek Open Platform. |
| "Cannot reach DeepSeek: ……" or "Cannot reach ChatGPT: ……" | The network cannot connect. Check your network (or proxy) and try again. |
| "DeepSeek Search is unreachable right now. Check your network and try again in a few minutes." | Web search is temporarily unavailable. Test again in a few minutes. |
| "ChatGPT web search is not available right now. Check your network or quota and try again in a few minutes." | Web search is temporarily unavailable or the quota is used up. Test again after a while. |
| "ChatGPT returned XX: ……" | ChatGPT rejected the request. What follows the colon is the reason it gave (for example, the quota is used up, or the selected model cannot be used with the current account). Choose another model or try again later. |
| "The ChatGPT sign-in has expired. Sign in again on the Settings page." | Click **Sign in with ChatGPT** below to sign in again. |

When "Chat" is ✓ but "Web search" is ✗, features that do not need search, such as AI analysis and AI reply, can be used, but company research cannot work properly.

> [!NOTE]
> A test really calls the AI once and runs one search, using a tiny amount of cost or quota. "Test result" stays on the page until you test again, switch "AI provider", or leave the Settings page.

#### Auto-analyze mail and messages

- Options: "Off", "On". The default is "Off".
- Steps to turn it on:
  1. Click **On**.
  2. A confirmation box titled "Auto-analyze mail and messages" appears: "Once this is on, every company with mail or site messages that have not been analyzed yet (older ones included) is analyzed right away, and again whenever new mail or messages come in. Each analysis of a company is one AI call, which costs API usage. Turn it on?"
  3. Click **On** to confirm; "Saved" appears at the bottom right. Click "Cancel" to keep it "Off".

  ![The confirmation before turning on auto-analysis](images/guide/ch06-ai-auto-analyze-confirm.png)

- When on: while the app is running, it checks about every 30 seconds. If any company has content that AI analysis has not read yet (on-site messages from job sites, or mail assigned to that company), the app automatically runs AI analysis once for every such company, without you clicking anything.
- After new content comes in (new messages from a job site sync, or new mail from a mail fetch), analysis usually starts within a minute. Combined with "Scheduled sync" for job sites and "Scheduled fetch" for Gmail, everything can run fully automatically.
- If an automatic analysis fails (for example, the AI is not set up or the balance is insufficient), the app does not keep retrying the same content. It tries again only after new content comes in or the app restarts. You can also run the analysis by hand in that case; see [10-3 AI analysis](#10-3-ai-analysis).

> [!WARNING]
> "Not read yet" here means not yet processed by AI analysis; it has nothing to do with whether you yourself have looked at the message. So when you turn this on, all companies synced earlier that have never been through AI analysis are analyzed within half a minute (this is what "right away" in the confirmation box refers to). If you have many companies, this uses a fair amount of AI cost or quota all at once.

#### Auto company research

- Options: "Off", "On". The default is "Off".
- When on: from the moment you turn it on, newly added offers (whether synced in or added by hand) are automatically queued for company research and researched one at a time. The app checks for newly added offers about every 30 seconds.
- Cases where research does not start automatically:
  - Offers that already existed before you turned it on. Research these by hand; see [8-2 Each column of the table](#8-2-each-column-of-the-table).
  - Offers whose company already has a research report (one report is shared by the same company).
  - Offers whose status is no longer active when they are added. Active means one of these four statuses: "Reviewing", "In selection", "On hold", "Offered".
- Each new offer is checked only once, right when it is added. If it did not meet the conditions at that time, it is not researched automatically later, even if the conditions change.
- If you turn it off and then on again, "newly added" is counted again from the moment you turned it back on.

![The "Auto-analyze mail and messages" and "Auto company research" switches](images/guide/ch06-ai-auto-switches.png)

> [!WARNING]
> Company research searches the web and calls the AI several times on every run. Each company takes a few minutes and uses much more cost or quota than other features. When many offers are synced in at once, automatic research keeps running for a long time. We recommend keeping it "Off" at first, trying research one company at a time on the offer detail page, and deciding whether to turn it on once you have checked the results and the cost.

> [!IMPORTANT]
> "Auto-analyze mail and messages" and "Auto company research" both work only while the app is running (the Settings page or browser does not need to be open), and both need the AI above to be set up. If the AI is not set up, you can still turn the switches on, but every automatic run will fail.

### 6-7. System

View the current version, and check for and install app updates. This card is at the bottom of the Settings page.

![The "System" card](images/guide/ch06-system-card.png)

| Item | Content |
|---|---|
| "Version" | The version currently installed, shown as "branch name · version number · date and time". When reporting a problem to someone, you can give them this line. |
| "Updates" | Two buttons, **Check for updates** and **Update**, with the result of the latest check below (for example "Up to date · checked XX", or "N new update(s):" followed by a list of the updates). When the latest check confirmed you are up to date, **Update** is gray. |
| "Automatic updates" | On the left, a drop-down list: "Off", "Every 1 d", "Every 3 d", "Every 7 d", "Every 1 d" by default, sets how often to check. When it is not "Off", two buttons appear on the right, "Notify only" and "Install", "Notify only" by default: the app only checks and notifies, it does not install, and "A new version is shown in the sidebar; it is installed only when you press Update" is shown below. With "Install", a new version is installed automatically as soon as it is found, the backend restarts if needed, and the page reloads automatically. |
| "Allow other devices" | "Off" / "On", "Off" by default. While it is off, only this computer can open the app; other devices only get a page saying so. A confirmation appears before it is turned on; once it is on, the addresses other devices can use (for example `http://192.168.1.5:10010`) are shown below it. See [3-6 Security notes](#3-6-security-notes). |

![The addresses shown once "Allow other devices" is on](images/guide/ch06-system-remote.png)

Opening the Settings page does not check for updates automatically. If no check has run since the app started, "No update check has run since the app started. Click “Check for updates” to see if there is a new version." is shown below "Updates"; just click **Check for updates**.

![When no update check has run since startup](images/guide/ch06-system-not-checked.png)

When the backend was not started by the start script, an extra line of gray text appears below "Updates": "The backend was not started by the start script, so the app has to be restarted by hand after an update". This line does not appear for an app started with the start script.

If the app folder was not obtained with git, or Git is not installed on the computer, the app cannot update itself: the card shows only the "Version" and "Allow other devices" rows, with red text explaining why.

The steps for each button, all the messages that may appear during an update, and the red text shown when the app cannot update itself are all described in [3-4 Updating the app](#3-4-updating-the-app).

> [!WARNING]
> With "Automatic updates" set to "Install", an update may happen at any time, interrupting any sync, research, or AI analysis in progress, which then has to be run again (a note to the same effect is also shown below this item). If you often leave the app running long batches of research, we recommend keeping it on "Notify only" and clicking **Update** by hand when the app is idle.

![The note shown after turning on automatic updates](images/guide/ch06-system-auto-update-on.png)


### 6-8. Slack notifications

Posts new mail, new job-site messages, new schedules and schedule reminders to a Slack channel, so you hear about them on your phone without the app open. This card is below the "Calendar sync" card.

Notifications go through a Slack **Incoming Webhook**, so first create an app of your own in Slack:

1. Open <https://api.slack.com/apps>, sign in with your Slack account, click **"Create New App"** → **"From scratch"**, give it any name (for example "Offer Manager") and pick the workspace that should receive the notifications.
2. Click **"Incoming Webhooks"** in the menu on the left and turn on the switch at the top right.
3. Click **"Add New Webhook to Workspace"** at the bottom, choose the channel to post to (a channel of your own or a DM to yourself works too) and click "Allow".
4. Copy the `https://hooks.slack.com/services/…` URL it creates.
5. Back in the app, go to "Settings" → "Slack notifications", paste the URL into "URL" and click **"Connect"**.

On "Connect" the app first posts a test message to the channel and keeps the URL only if that worked; if the URL is wrong or Slack refuses it, you see "Posting to Slack failed: …" and nothing is saved.

| Item | Description |
|---|---|
| "Status" | Shows "Connected (…last 4 characters of the URL)". **"Send test"** posts another test message; after **"Disconnect"** nothing is posted any more (the webhook itself stays in Slack; delete it on Slack's app page if you no longer need it). Below it is the time of the last post, or, in red, when and why posting failed. |
| "What to post" | Four check boxes, all ticked after connecting; a change is saved at once (see the list below). |

- **New mail**: unread mail new in the Gmail inbox. Mail already assigned to a company shows the company, otherwise the sender, plus the subject and the opening of the text. The whole inbox read by the first fetch, mail from excluded senders and mail already read in Gmail are not posted. Several mails from one fetch are combined into one post.
- **New job-site messages**: company messages synced from OfferBox / TechOffer, combined into one post per sync, listing per company how many arrived and the opening of the latest. Old messages read by the first sync of a site are not posted.
- **New schedules**: schedules added by hand, from AI analysis, or imported from Google / iCloud Calendar, with company, title, time, place and meeting link. Schedules that are already over are not posted (so the past 30 days imported when a calendar is first connected are not).
- **Schedule reminders**: a reminder at each schedule's reminder time (for example 1 hour before it starts), at the same time as the reminder in the app. Schedules without a reminder or marked done are not reminded; a schedule whose time changed is reminded again for the new time.

The notifications are written in the "AI output language" ([6-2 General](#6-2-general)).

> [!NOTE]
> The backend posts the notifications: the settings page or browser need not be open, but the app (backend) must be running. New mail and messages are only posted after each fetch / sync, so to hear about them promptly set up scheduled fetches and syncs for Gmail and the job sites ([6-3 Job sites](#6-3-job-sites), [6-4 Gmail](#6-4-gmail)).

> [!CAUTION]
> The opening of mail and messages and the meeting links of schedules are sent to Slack, where every member of the channel can see them. Pick a channel of your own or a DM; the webhook URL works like a password, so do not share it.

---

## 7. Adding offers

There are two ways to get an offer into the app:

- **Sync from a job site**: the app opens OfferBox / TechOffer for you, reads the offers, job postings and messages on the site, and saves them. Use this for offers you receive on those two sites.
- **Add by hand**: you fill in a form yourself. Use this for offers that come through other channels, such as a company contacting you directly, other job sites, or in-person events.

You can mix both methods. Synced offers can be edited later just like ones you added by hand.

### 7-1. Syncing from a job site (OfferBox / TechOffer)

#### Before you sync

- Google Chrome must be installed on your computer. Sync works by operating a Chrome browser.
- The Chrome used for sync has its own separate profile and does not affect the Chrome you normally use (bookmarks and login states are kept apart). The profile is stored in the `backend/data/offerbox_profile` and `backend/data/techoffer_profile` folders, and the login state is kept there too, so once you have logged in, you usually do not need to log in again the next time you sync.
- Whether you saved the site's account and password in the settings decides how Chrome behaves when you click "⟳ Sync now":

| "Account" and "Password" in the settings | How Chrome behaves during sync | What you need to do |
|---|---|---|
| Neither is filled in, or only one is | A visible Chrome window opens and closes automatically when the sync ends | Nothing if you are already logged in; if the login has expired, log in yourself in that window |
| Both are filled in | Chrome runs in the background and **shows no window** | Nothing. When a login is needed, the app fills the account and password into the login form and submits it automatically |

For how to fill in the account and password, see [6-3 Job sites](#6-3-job-sites).

> [!IMPORTANT]
> Sync opens pages on the site to read their content, so **messages / offers on the site may become marked as read**:
>
> - **OfferBox**: every sync opens each company's message thread (offers that have already ended are opened only the first time), and threads that were opened become read on OfferBox. Offer detail pages are not opened.
> - **TechOffer**: an offer page is opened only when needed (the first time the offer is read, or when the site has messages newer than those in the app), and offers that were opened become read on TechOffer.
>
> The sync dialog also states this at all times: "The sync opens message threads or offer pages on OfferBox to read them, so those messages may show as read on the site. New messages brought in by the sync are marked unread in this app; check them here." In the app it is the other way around: synced company messages are always marked unread at first, so you can check them in the app. Sync only reads content. It does not click accept / decline on the site, and it does not send any messages.

#### Starting a sync

1. In the left menu, click **Settings**.

   ![Click "Settings" in the left menu](images/guide/ch07-nav-settings.png)

2. Scroll down to the **Job sites** card. In the card, OfferBox and TechOffer each have their own column, and each column contains, from top to bottom, "Account", "Password" and "Scheduled sync".

   ![The "Job sites" card on the Settings page](images/guide/ch07-sites-card.png)

3. In the column of the site you want to sync, click **⟳ Sync now** to the right of the "Scheduled sync" drop-down.

   ![The "⟳ Sync now" button to the right of the "Scheduled sync" drop-down](images/guide/ch07-sync-now-button.png)

4. The button text changes to "⟳ Syncing…" and the button border turns blue, which means the sync has started in the background. Hover over the button to see a description of the current step (the same as the status line in the dialog).

   ![While syncing, the button changes to "⟳ Syncing…"](images/guide/ch07-syncing-button.png)

5. When no account and password are saved and you need to log in in the Chrome window, the Chrome window used for sync opens, and at the same time a dialog titled "Sync from OfferBox" (or "Sync from TechOffer") opens automatically. When the account and password are saved, Chrome logs in automatically in the background, and the dialog does not open automatically.

   ![The sync dialog that opens automatically at the login stage](images/guide/ch07-dialog-auto-open.png)

6. To check the progress (for example, when the dialog did not open automatically), click the **⟳ Syncing…** button again to open it. You do not have to open it; the sync continues as usual.

> [!NOTE]
> The two sites can be synced at the same time without affecting each other. Only one sync runs for the same site at a time: clicking the button again while a sync is running only opens the progress dialog and does not start a second sync.

#### The sync dialog

From top to bottom, the dialog shows: four steps, a line with the current status (with a small spinning circle in front while it is running), the hint text shown when you need to log in by hand, a note about messages being marked as read on the site, the result numbers when it is finished, and the buttons at the bottom.

![Overall layout of the sync dialog](images/guide/ch07-dialog-overview.png)

**The four steps**

| Step | Text shown | What this step does |
|---|---|---|
| 1 | "Open Chrome" | Starts the Chrome used for sync and opens the site. The status line shows "Opening Chrome…" (right after the dialog opens, it may briefly show "Starting…"). |
| 2 | "Log in" | Checks the login state and logs in if needed. |
| 3 | "Read offers" | Reads the offer list, job postings and messages. |
| 4 | "Save" | Writes what was read into the app. The status line shows "Saving…". |

The step in progress has a blue border, and its number dot is white on blue; the number of a finished step turns into a green ✓. When everything is finished, all four steps show ✓. If the sync fails, the step where the error occurred shows a red ✗ and the earlier steps keep their ✓; see the status line below for the reason. If the sync is cancelled, the steps finished before also keep their ✓.

![Step bar: finished steps show ✓, the step in progress has a blue border](images/guide/ch07-dialog-steps.png)

![When sync fails, the failed step shows a red ✗](images/guide/ch07-dialog-failed.png)

**Statuses you see in the "Log in" stage**

| Status line text | When it appears | What you need to do |
|---|---|---|
| "Log in to OfferBox in the Chrome window that opened" | No account and password are saved, and the Chrome window has opened | Switch to that Chrome window and log in as usual (email and password, Google, LINE and so on all work). If you are already logged in, you do not need to do anything; it moves on to the next step automatically. |
| "Logging in to OfferBox…" | The account and password are saved, and Chrome is checking the login state in the background | Wait |
| "Logging in to OfferBox with the account from the settings…" | The account and password are saved, and the app has filled them into the login form and submitted it | Wait |

(When syncing TechOffer, the site name in the text is TechOffer.)

![The sync dialog while waiting for a manual login](images/guide/ch07-dialog-wait-login.png)

![The sync dialog during automatic login](images/guide/ch07-dialog-auto-login.png)

When a Chrome window has actually opened and is waiting for you to log in, there is also a hint below the status line: "A Chrome window has opened. Log in to OfferBox there. After you log in, everything is read automatically and the window closes when it is done. Once the OfferBox account and password are saved in the settings, the sync logs in by itself in the background and no window opens." When the account and password are saved and Chrome shows no window, this hint is not shown.

The dialog also always shows a note: "The sync opens message threads or offer pages on OfferBox to read them, so those messages may show as read on the site. New messages brought in by the sync are marked unread in this app; check them here." (See "Before you sync" above.)

These rules also apply to logging in:

- A manual login is waited for up to **15 minutes**. If the time runs out, or you close the Chrome window, the sync ends with "Login not completed (window closed or timed out)".
- Automatic login **submits the form only once** per sync, and does not retry even if the password is wrong (to avoid locking the account). If the login has not succeeded about 20 seconds after submitting, or no email / password form to fill in is found within about 20 seconds, the sync ends with "Auto login to OfferBox did not work. Check the account in the settings".
- Automatic login only fills in the site's own email / password form. It does not click buttons such as "Sign in with Google" or "Sign in with LINE", and it does not fill in anything on Google's login page.
- Sometimes TechOffer only finds out that the login has expired when it starts reading the list. In that case the step goes back from "Read offers" to "Log in"; handle it as described in the table above.

> [!TIP]
> If you normally log in to the job site with a Google / LINE account, or the login requires a verification code, automatic login cannot complete. In that case, clear that site's "Account" and "Password" in the settings, then click "⟳ Sync now". A visible Chrome window opens so you can log in by hand.

**Statuses you see in the "Read offers" stage**

| Status line text | Meaning |
|---|---|
| "Logged in, reading the offer list…" | The login succeeded and reading starts |
| "Reading the offer list (waiting)… 12 read so far" | OfferBox: reading the list page by page. The text in parentheses is the list category on the site, in the order waiting, approved, all; the number is how many offers have been read so far |
| "Reading job postings… 3/10 company name" | OfferBox: opening each company's job posting pages (up to 5 job postings per company) |
| "Reading messages… 3/10 company name" | OfferBox: reading each company's messages |
| "Read 15 offers (unanswered 3, hold 1, …)" | TechOffer: finished reading the list; the parentheses show the count for each category on the site |
| "Reading offer details (pay & messages)… 3/10 company name" | TechOffer: opening the offer pages that need to be read |
| "company name: failed to read job postings: …" "company name: failed to read messages: …" "company name: failed to read details: …" | A page for one company could not be read. That company is skipped, the other companies are still read, and the sync is not interrupted |

![Reading stage: the status line shows which company is being read](images/guide/ch07-dialog-fetching.png)

When you have many offers, the first sync opens the pages company by company and may take several minutes. Later syncs skip job postings that were already read and messages that were already saved, so they are usually faster.

**Buttons in the dialog**

| Button | When it appears | What happens when you click it |
|---|---|---|
| **Cancel sync** (red) | While the sync is running (no longer shown once the "Save" step is reached, because saving cannot be cancelled partway) | Stops the sync immediately and closes the Chrome used for sync. The status line shows "Cancelled". Content that was read but not yet saved is discarded, and the data in the app does not change. No notification appears in the lower-right corner after cancelling. |
| **Run in background** | While the sync is running | Only closes the dialog; the sync keeps running. |
| **Retry** | After the sync fails or is cancelled | Starts a new sync. |
| **Close** (blue) | After the sync ends (succeeded, failed or cancelled) | Closes the dialog. |
| The ✕ in the upper-right corner | Always | Same as "Run in background" / "Close": only closes the dialog. Pressing Esc or clicking the dark area outside the dialog does the same. |

![The dialog after cancelling a sync](images/guide/ch07-dialog-cancelled.png)

#### Running in the background

The sync itself runs in the app's background; the dialog is only for watching the progress. So:

- After closing the dialog with **Run in background**, you can go to other pages and do other things; the sync does not stop.
- To see the progress again, go back to "Settings" → "Job sites" and click the **⟳ Syncing…** button in that column. The dialog opens again.
- The sync keeps going until it finishes even if you close the browser tab. But if you quit the app (close the command-line window that opened when you started the app), the sync is interrupted.
- When no account and password are saved and you need to log in by hand, "Run in background" cannot log in for you: the Chrome window keeps waiting for you to log in, for up to 15 minutes.

![After the dialog is closed, the sync keeps running in the background](images/guide/ch07-run-in-background.png)

#### When the sync is finished

- If the dialog is open: all four steps turn into ✓, the status line changes to a green "Done: 2 added, 1 updated, 15 read; 4 new postings, 3 new messages", three large numbers are shown below it, and only **Close** remains at the bottom:

  | Number | Meaning |
  |---|---|
  | "Added" | The number of offers newly created in this sync |
  | "Updated" | The number of existing offers whose reply deadline, offer link, site status, or empty position / location / tags changed in this sync (offers that only got new messages or new job postings are not counted) |
  | "Read" | The total number of offers read from the site in this sync (including ones with no changes) |

  ![The dialog after the sync is finished](images/guide/ch07-dialog-done.png)

- If you are on the Settings page (whether the dialog is open or closed): a notification appears in the lower-right corner for about 6 seconds, showing the site name followed by the sentence above, for example "OfferBox Done: 2 added, …".

  ![The notification in the lower-right corner when the sync is finished](images/guide/ch07-done-toast.png)

- If you have already left the Settings page, no notification appears. Just go to "Offer list" to see the results.
- The Chrome (window) used for sync closes automatically, and the "⟳ Syncing…" button changes back to "⟳ Sync now".

After the sync is finished, the app contains the following:

- New offers appear in the "Offer list". Their "Source" is OfferBox or TechOffer, and their status is set automatically from the status on the site (see the table below).
- Each new offer's progress log has an entry such as "Received an offer from OfferBox (承認待ち)", with the time it was received on the site.
- The job postings and messages that were read are saved in the matching offer; view them on the details page described in [Chapter 9 Offer detail page](#9-offer-detail-page). New messages from the company are unread in the app, and a "New messages" badge appears in the offer list and on the overview page; an entry such as "OfferBox: 3 new message(s)" is also added to the progress log (at most one per company per sync). Messages you sent yourself on the site are saved too, but are not counted as unread.
- The company logo is saved and shown in the list and on the details page.
- If any previously imported mail is waiting for this company, it is assigned to the new offer automatically.
- If "Auto company research" is turned on in the settings, new offers whose status is still in progress and whose company has no research report yet are queued for research automatically; if "Auto-analyze mail and messages" is turned on, new messages are analyzed by AI automatically. Both start within about half a minute after the sync ends.

![After the sync, the new offers appear in the Offer list](images/guide/ch07-offers-after-sync.png)

**How site statuses map to app statuses**

The status of a new offer is decided by the status text shown on the site:

| Site | Status on the site contains | Status in the app |
|---|---|---|
| OfferBox | 承認待ち, 再オファー | "Reviewing" |
| OfferBox | 承認済 | "In selection" |
| OfferBox | 内定 | "Offered" |
| OfferBox | 辞退, 取り消し, 取消, 期限切れ | "Declined" |
| OfferBox | 終了, 見送 | "Closed" |
| TechOffer | 未回答, 保留 | "Reviewing" |
| TechOffer | 受諾済み (offer accepted, selection in progress) | "In selection" |
| TechOffer | 内定 | "Offered" |
| TechOffer | 終了 | "Closed" |

Any status that does not match is treated as "Reviewing". An OfferBox offer that was cancelled automatically because the reply deadline passed counts as "Declined" in the app. An OfferBox offer that you have already accepted and that only appears in the "承認済み" category is treated as "承認済み" even if its card shows no status text.

#### When the sync fails

When it fails, the step that failed shows a red ✗ and the steps already done keep their ✓, the status line shows the reason in red, and **Retry** and **Close** appear at the bottom. If you are on the Settings page, a red notification (the site name followed by the reason) also appears in the lower-right corner for about 6 seconds.

![The dialog when the sync fails](images/guide/ch07-dialog-error.png)

| Status line text | Cause | What to do |
|---|---|---|
| "Login not completed (window closed or timed out)" | You did not log in within 15 minutes, or the Chrome window was closed before you logged in | Click **Retry** and log in in the window that opens |
| "Auto login to OfferBox did not work. Check the account in the settings" | The saved account or password is wrong, or the site requires a different way to log in (Google / LINE, a verification code and so on) | Correct the account and password in the settings, or clear both and log in by hand instead |
| "Read failed: …" | Something went wrong while reading: the network was disconnected, the Chrome window was closed midway, the site's pages were redesigned, and so on | Check your network and click **Retry**; if it keeps failing, check the log |
| "The Chrome window was closed" | TechOffer: the window was closed while the list was being read | Click **Retry**, and do not close the window used for sync |
| "Timed out: could not read the TechOffer offer list" | TechOffer: the offer list could not be read within 15 minutes | Click **Retry** |
| "The sync process exited unexpectedly. See offerbox_sync.log for details" | The sync program could not run properly (a common cause is that Google Chrome is not installed on the computer) | Make sure Chrome is installed; check the log |
| "Sync failed: …" | The sync program could not start, or an error occurred while saving | Check the log, restart the app and try again |
| "A sync is already running" (shown as a notification in the lower-right corner when you click "⟳ Sync now"; shown in the status line when you click "Retry") | A new sync cannot start for this site right now, for example because the app is using the same Chrome profile to send a reply to this site | Wait a moment and click again |

> [!TIP]
> The detailed log of each sync is saved in `backend/data/offerbox_sync.log` and `backend/data/techoffer_sync.log`. The log is cleared and rewritten every time a sync starts, so it only contains the most recent sync. If you want to ask for help with a problem, copy this file somewhere before the next sync.

A failed or cancelled sync does not change any existing data in the app: everything is saved at once only after all reading is complete.

#### Merge rules for repeated syncs

The app identifies an offer by "site + ID on the site", so no matter how many times the same offer is synced, there is only one entry and no duplicates.

> [!NOTE]
> Offers added by hand have no site ID. If you first added a company by hand and later sync an offer from the same company from the site, the app will have two entries, and you need to delete one of them yourself.

For offers that already exist in the app, a repeated sync handles them by the following rules:

| Content | On a repeated sync |
|---|---|
| Reply deadline | When the site has a deadline that differs from the one in the app, **the site's value overwrites it** (even if you changed it by hand) |
| Offer link | When the address on the site differs from the one in the app, the site's value overwrites it |
| Status on the site | Updated when it changes, and an entry such as "OfferBox status: 承認待ち → 承認済み" is added to the progress log |
| Status in the app | Checked only in the sync in which the site status changes: it follows the site only if **you have not changed the status yourself** (the status in the app is still the one that matched the previous site status), and it only moves forward, never back (an offer that is already "Accepted", "Declined", "Rejected" or "Closed" no longer changes). When it follows, an entry such as "Status: Reviewing → In selection" is added to the progress log |
| Work location, position, tags | The site's content is filled in only when the field in the app is **empty**; existing content is not overwritten |
| Notes | Written only once when the offer is created, and **never changed** afterward |
| Company, source, monthly pay, received date, work style, contact, company type, interest, next action | Not changed by sync |
| Job postings | Only new ones are added; saved ones do not change |
| Messages | Only new ones are added; saved messages and the read / unread marks you set in the app do not change |
| Company logo | Fetched again when the logo address on the site changes |

A few more points:

- Monthly pay is not brought over from the site: offers created by sync have an empty "Monthly pay", which you can fill in yourself or let company research fill in. Salaries read from job postings are shown only in the job postings on the details page.
- Reply deadline: for OfferBox, it is calculated from the "返信期限" label on the site (a specific date, or the number of days remaining); for TechOffer, the number of days remaining given by the site is converted to a date.
- When an offer is created, its "Position" is the offer title on the site. For the "Received date", OfferBox uses the date shown on the site; TechOffer uses the date of the latest message of the offer at the time of the first sync.
- When an offer is created, its "Notes" contain the offer title, a summary of the body and so on from the site (plus industry, headquarters and listing status for OfferBox; plus the catchphrase, special selection track and AI recommendation text for TechOffer). Its "Tags" are the interview format, industry and listing status on the site (OfferBox), or "注目" and the special selection marks (TechOffer).
- "Work location": OfferBox uses the work location on the site; TechOffer uses the company's address.
- To open fewer pages: on OfferBox, a company whose job postings have already been read is not read a second time, and job postings are not read for offers that had already ended (declined, cancelled, closed and so on) when they were first read; messages are read on every sync for offers in progress, and only once for ones that have ended. On TechOffer, an offer page is opened only the first time it is read or when there are new messages.
- Offers that have been deleted on the site, or are no longer visible there, are not deleted from the app.
- Site notices mixed into the OfferBox list (event information and so on) are skipped automatically and do not become offers.

#### Scheduled sync vs. "Sync now"

When you choose an interval in "Scheduled sync" in the settings, the app syncs automatically at that interval; for how to set it, see [6-3 Job sites](#6-3-job-sites). It uses exactly the same rules for reading, saving and merging as clicking "⟳ Sync now" by hand. The only differences are these:

| | "⟳ Sync now" | Scheduled sync |
|---|---|---|
| How it starts | You click the button | Starts automatically when the time comes (the app checks about every 30 seconds whether it is time) |
| When no account and password are saved | A Chrome window opens and waits for you to log in by hand | **Does not run**, and the status is recorded as "Scheduled sync skipped: save the OfferBox account and password in the settings first (it runs in the background, so nobody can log in by hand)" |
| Chrome window | Shown when no account and password are saved; not shown when they are saved | Never shown |
| Progress dialog | Opens automatically at the login stage | Usually does not open. If you open (or reload) the Settings page while a scheduled sync is running, the button shows "⟳ Syncing…" and you can click it to see the progress; if the Settings page has stayed open without being reloaded, the button does not change by itself, and clicking "⟳ Sync now" switches it to showing the progress of this sync (without starting a second one) |
| Completion notification | Shown in the lower-right corner if you are on the Settings page | Shown only if you opened the Settings page while the sync was running and stayed there until it ended |

![With scheduled sync turned on, the next run time is shown to the right of the button](images/guide/ch07-scheduled-select.png)

Also:

- If the site is already syncing when a scheduled sync is due (for example, you just clicked the button by hand), that scheduled sync counts as done and does not run again.
- Scheduled sync only works while the app is running.

### 7-2. Adding by hand

Offers from outside the job sites (a company contacting you directly, other recruiting sites, events and so on) need to be added by hand.

#### Steps

1. Click the blue **＋ New offer** button at the bottom of the left menu. This button is visible on every page; when the menu is collapsed, only "＋" is shown, and hovering over it shows "New offer".

   ![The "＋ New offer" button at the bottom of the left menu](images/guide/ch07-new-offer-button.png)

2. A form titled "New offer" opens, with the cursor already in the "Company" field.

   ![The "New offer" form right after it opens](images/guide/ch07-offer-form-empty.png)

3. Fill in the fields. The only required field is "Company", marked with a red *; everything else can be left empty and filled in later.

   ![An example of a filled-in form](images/guide/ch07-offer-form-filled.png)

4. Click **Save** in the lower-right corner. While saving, the button shows "Saving…" and cannot be clicked again.
5. When it is saved, "Offer added" appears in the lower-right corner, the form closes, and the details page of the offer opens automatically.

   ![After saving, the details page of the new offer opens automatically](images/guide/ch07-offer-added.png)

To give up, click **Cancel**, click the ✕ in the upper-right corner, press Esc, or click the dark area outside the form; the form closes right away.

> [!WARNING]
> Closing the form does not ask for confirmation, and everything you have filled in is lost. When you have filled in a lot, be careful not to click outside the form by mistake.

#### Each field in the form

| Field | Required? | How to fill it in | Where it is used |
|---|---|---|---|
| "Company" | **Required** | The company name, up to 200 characters. The gray hint in the box is "Company name". | The name shown on every page; company research investigates the company by this name; mail is assigned to the company automatically by this name. |
| "Position" | Optional | Free text. The gray hint is "e.g. Backend Engineer". | Below the title on the details page, and on the overview page; searchable from the list. |
| "Source" | Optional | You can type directly, or pick "TechOffer" or "OfferBox" from the suggestions the browser offers. **"TechOffer" is filled in by default**; if that is not right, change it (for example, to the company's website or a school referral). If you clear it and save, the source is recorded as "Other". | The source icon in the list and the "All sources" filter; the "Source performance" section on the overview page groups by it. |
| "Company type" | Optional | Choose from the drop-down: "Undecided", "Dream", "Watching", "Practice". The default is "Undecided". | The "Company type" column and the "All company types" filter in the list; the upper-right corner of the details page. You can also change it directly in the list later. |
| "Offer link" | Optional | The URL of the offer page. The gray hint is `https://`. | Once filled in, the company name on the details page becomes a link that opens the original offer in a new tab. |
| "Minimum monthly pay (JPY)" | Optional | A number in yen. The gray hint is "e.g. 250000". | The "Monthly pay" column in the list; sorting by "Monthly pay". |
| "Maximum monthly pay (JPY)" | Optional | Same as above (no gray hint). | Same as above. When both are filled in, a range is shown; when only one is filled in, it is shown as "¥250K〜" or "〜¥290K". |
| "Work location" | Optional | Free text. The gray hint is "e.g. Tokyo". | The "Location" column in the list; searchable from the list. |
| "Work style" | Optional | Choose from the drop-down: "Undecided", "Remote", "Hybrid", "On-site". The default is "Undecided". | Shown after the location in the "Location" column of the list, as in "Tokyo · Hybrid". |
| "Received date" | Optional | Click to open the calendar and pick a date. **The default is today** (when the calendar opens, today is shown selected with a blue background). | The "Received" column and the default sort order in the list; the "Offers received per month" and "Added in last 7 days" figures on the overview page are counted by it. |
| "Reply deadline" | Optional | Click to open the calendar and pick a date. Empty by default. | "Reply deadlines" on the overview page; sorting by "Deadline" in the list. |
| "Contact" | Optional | Free text, such as the name or email address of the HR person or recruiter. The gray hint is "HR / recruiter". | Basic info on the details page; the app also uses it when assigning mail to the company automatically (for example, the sender's email address). |
| "Next action" | Optional | The next thing you need to do. The gray hint is "e.g. Reply with interview times". | The "Next action" column in the list; "Next actions" on the overview page. |
| "Action date" | Optional | Click to open the calendar and pick the day you plan to do the thing above. | The date and the "n days overdue / Today / in n days" label in "Next actions" on the overview page. |
| "Tags (comma separated)" | Optional | Keywords separated by commas. The gray hint is "Go, SaaS, foreign-owned". | Searchable from the list. |
| "Interest" | Optional | Click a star to give 1–5 points; click the same star again to reset it to 0. The default is 0. Hovering over a star shows "Interest 3/5". | Basic info on the details page; sorting by "Interest" in the list. |
| "Notes" | Optional | Multi-line text. The gray hint is "Offer details, tech stack, impressions…". | The "Notes" tab on the details page; searchable from the list. |

A few notes:

- **Status** is not in the form: every offer you add by hand starts as "Reviewing", and you move it forward on the details page later.
- The **monthly pay** boxes go in steps of 1,000 yen (each click on the up / down arrows at the right of the box adds or subtracts 1,000), and only accept values of 0 or more that are multiples of 1,000. If you enter a negative number or one that is not a multiple of 1,000 (such as 250500), clicking "Save" makes the browser show its own message next to the box and the form is not saved; change it to a multiple of 1,000.
- When both monthly pay fields are filled in, the minimum cannot be higher than the maximum; otherwise, "Minimum monthly salary cannot be higher than the maximum" appears in the lower-right corner when you save.
- If you click Save without a company name (or with only spaces), "Please enter the company name" appears in the lower-right corner.

  ![The message shown when the company name is missing](images/guide/ch07-form-need-company.png)

- If you clear "Source" and save, the offer has no source: no source icon is shown in the list, and in "Source performance" on the overview page it is grouped under a source with a blank name. We recommend always filling in a source.
- More detailed items, such as the company My Page URL / account / password and the type and notes of the next action, are not in this form; fill them in on the details page after saving.

**How to pick a date** (the same for "Received date", "Reply deadline" and "Action date")

1. Click the date box and a calendar opens below it (above it if there is not enough room below). Weeks start on Monday, today has a blue border, and the selected day is white on blue; "Received date" defaults to today, so today has a blue background when the calendar opens.

   ![The calendar that opens when you click the date box](images/guide/ch07-datepicker-day.png)

2. Click the left / right arrows to switch to the previous / next month. Click the year and month title in the middle to switch to a grid of 12 months and pick a month directly (the left / right arrows then switch the year); after you pick a month, it goes back to the day grid.

   ![Click the year and month title to pick a month directly](images/guide/ch07-datepicker-month.png)

3. Click a day to select it and close the calendar.
4. **Clear** in the lower-left corner of the calendar (shown only when a date is already set) clears the date; **Today** in the lower-right corner selects today directly.
5. You can also use the keyboard: with the date box focused, press ↓ to open the calendar, use the arrow keys to move between dates, PageUp / PageDown to switch months, Enter to select, and Esc to close only the calendar (it does not close the form).
6. Clicking anywhere outside the calendar closes it without changing the date.

#### What happens automatically after saving

- An entry "Offer added (Reviewing)" is added to the progress log automatically, dated with the "Received date" (or the current time if it was not filled in).
- If any previously imported mail is waiting for this company, it is assigned to it automatically.
- If "Auto company research" is turned on in the settings, the company is added to the research queue automatically within about half a minute (unless the company already has a research report).

#### Editing an offer

The "New offer" form is only for creating offers. Existing offers (including synced ones) are edited on the details page: click the row in the "Offer list" to open the details page, then use the ✎ in the upper-right corner of the "Basic info" card to change the company, position, source, monthly pay, dates and other items. For details, see [Chapter 9 Offer detail page](#9-offer-detail-page).

Only one thing can be changed without opening the details page: the company type, which you can change directly with the drop-down in the "Company type" column of the "Offer list".

#### Deleting an offer

1. In the "Offer list", click the row you want to delete to open the details page.
2. Click the red **Delete** in the upper-right corner of the page.

   ![The "Delete" button in the upper-right corner of the details page](images/guide/ch07-delete-button.png)

3. A confirmation box titled "Delete offer" appears, with the text "Delete "company name"? Its schedules, this company's version of the ES and other records are deleted with it (the base ES is not affected). This cannot be undone."

   ![The confirmation box before deleting](images/guide/ch07-delete-confirm.png)

4. Click **Delete** to confirm (clicking **Cancel** does nothing).
5. "Deleted" appears in the lower-right corner, and you return to the "Offer list".

   ![After deleting, you return to the Offer list](images/guide/ch07-deleted-toast.png)

> [!CAUTION]
> Deleting cannot be undone. The offer's progress log, schedules, messages, job postings, AI analysis, uploaded images and videos and so on are all deleted with it; see the table below.

| Content | When the offer is deleted |
|---|---|
| Progress log, schedules, messages synced from the site, job postings | Deleted with it |
| AI analysis results (to-dos, schedule candidates and so on) | Deleted with it |
| Uploaded images, videos, recordings and their groups, video analyses | Deleted with it (the files are also deleted from your computer) |
| Interview questions prepared specifically for this company | Deleted with it |
| Replies / mails saved under this company (waiting to be sent, drafts and so on) | Deleted with it |
| Company logo | Deleted with it |
| Mail assigned to it | The mail itself is kept and goes back to having no company assigned |
| This company's company versions of the ES (including the modules for this company only) | Deleted with it (the base ES is not affected) |
| Company research report | Kept (it is saved by company name, so it can still be used if you add a company with the same name later) |

> [!WARNING]
> If you delete an offer that was synced from a job site, as long as it is still on the site, the next sync will **add it back** as a new offer (the notes, status and so on you entered before are not restored). If you do not want to see it anymore, do not delete it; instead, change its status to "Declined" or "Closed" on the details page, and it will not appear in the list by default.

The "Offer list" page itself has no delete button, and you cannot delete several offers at once.

---

## 8. Offer list

Click **Offer list** in the left menu to open it. This page lists your offers in a table, one offer per row, and you can search, filter and sort them.

From top to bottom, the page has two parts: a row of filter controls at the top, and the table below.

![The whole Offer list page](images/guide/ch08-page-overview.png)

> [!NOTE]
> By default, the list shows only offers that are still in progress: offers with the status "Declined", "Rejected" or "Closed" are hidden. If you cannot find an offer, first change the status filter to "All".

This page has no "New", "Sync" or "Delete" buttons: add new offers with "＋ New offer" at the bottom of the left menu, sync from job sites in "Settings" → "Job sites", and delete on the details page (all described in [Chapter 7 Adding offers](#7-adding-offers)).

### 8-1. Filtering and sorting

At the top there are five controls from left to right. When you change any of them, the table refreshes automatically after about 0.2 seconds (no need to press Enter or click a button).

![The five filter and sort controls at the top of the list](images/guide/ch08-filters-bar.png)

| Control | Default | Description |
|---|---|---|
| Search box | Empty | The gray hint is "Search company, position, tags, notes…". After you type text, only offers whose company, position, tags, notes or work location contain that text are shown. |
| Status | "Active" | See the table below. Hovering over it shows the explanation: ""Active" hides declined / rejected / closed by default; pick "All" to see them too". |
| Source | "All sources" | You can pick "TechOffer" or "OfferBox". |
| Company type | "All company types" | You can pick "Dream", "Watching" or "Practice". Offers with no company type set are shown only under "All company types". |
| Sort | "Sort: Received date" | See the sort table below. |

You can combine several conditions; the result is the offers that meet all of them.

![After you type search text, only matching offers remain in the table](images/guide/ch08-search.png)

When any of the search text, status, source or company type is set, **Clear filters** appears at the far right. Clicking it resets all five controls to their defaults (the sort also goes back to "Received date"). This button does not appear if you have only changed the sort.

![The "Clear filters" button that appears after you set a filter](images/guide/ch08-clear-filters.png)

**Options in the status drop-down**

| Option | Which offers are shown |
|---|---|
| "Active" | Offers in these five statuses: "Reviewing", "In selection", "On hold", "Offered", "Accepted"; that is, everything except "Declined", "Rejected" and "Closed" |
| "All" | All statuses |
| "Reviewing", "In selection", "On hold", "Offered" under the group "Pipeline" | Only the selected status |
| "Accepted", "Declined", "Rejected", "Closed" under the group "Outcome" | Only the selected status |

![Options in the status drop-down](images/guide/ch08-status-dropdown.png)

When you come here from the overview page, several statuses may be filtered at once; in that case the drop-down gets an extra combined option such as "Offered / Accepted".

![A combined status filter when you come from the overview page](images/guide/ch08-status-combo.png)

**Sort options**

| Option | Order |
|---|---|
| "Sort: Received date" | Newest received date first; offers without a received date come last |
| "Sort: Last updated" | Most recently modified first (editing, status changes, sync updates, and adding progress log entries or schedules all count) |
| "Sort: Deadline" | Earliest reply deadline first (deadlines that have already passed are also sorted to the front); offers without a deadline come last |
| "Sort: Monthly pay" | Highest monthly pay first (uses the maximum monthly pay if set, otherwise the minimum); offers without monthly pay come last |
| "Sort: Interest" | Most stars first; with the same number of stars, the most recently updated comes first |
| "Sort: Research score" | Highest raw research score first; offers without a score yet come last |

![Options in the sort drop-down](images/guide/ch08-sort-dropdown.png)

> [!TIP]
> The current filters and sort are written into the browser's address bar. The conditions remain after you reload the page, and if you bookmark this address in the browser, you can open the list with the same conditions directly next time.

The source drop-down normally has only two options, TechOffer and OfferBox. To see only offers from another source (one you typed yourself when adding by hand), click that source's name in the "Source performance" table on the overview page; the drop-down then temporarily gets that source as an extra option.

### 8-2. Each column of the table

Clicking an empty area or text in a row opens the details page of that offer ([Chapter 9 Offer detail page](#9-offer-detail-page)). The whole row changes color when you hover over it. The exceptions are the "Status" and "Company type" columns and the badges and buttons in the row: they have their own functions (or do not respond to clicks), and clicking them does not open the details page.

![The nine columns of the table](images/guide/ch08-table-columns.png)

| Column | What it shows |
|---|---|
| "Company" | The company logo, the source icon, the company name, and badges when there are things to deal with (see below). |
| "Status" | A colored status label: "Reviewing", "In selection", "On hold", "Offered", "Accepted", "Declined", "Rejected", "Closed". You can only view it here, not change it; to change the status, go to the details page. |
| "Monthly pay" | Shown in thousands of yen: "¥265K–¥290K" when both are set (only one number if they are the same), "¥245K〜" when only the minimum is set, "〜¥290K" when only the maximum is set, and "—" when neither is set. |
| "Location" | The work location and work style, such as "Tokyo · Hybrid"; "—" when neither is set. |
| "Received" | The received date; "—" when not set. |
| "Schedule" | All schedules of this company that have not ended yet, one per line (see below); "—" when there are none. |
| "Company type" | A drop-down for the company type that you can change directly (see below). The star-rating "Interest" is not shown in the list; you view and change it on the details page. |
| "Research" | The company research score, or a **Research** button (see below). |
| "Next action" | The offer's "Next action"; "—" when not set. Long text is cut off with "…" at the end; hovering over it shows the full information: type, content, date and notes, separated by "·". |

When the window is narrow, the table can be scrolled left and right: at a window width of about 1360 pixels the nine columns do not fit, and you need to scroll right to see the "Research" and "Next action" columns. The list has no pages; all matching offers are listed. When no offers match, "No offers match the filters" is shown below the table. If loading fails, "Failed to load: …" appears in the lower-right corner.

![When no offers match](images/guide/ch08-empty.png)

#### Company column: logo, source icon and badges

- **Logo**: offers synced from job sites show the company logo. When there is no logo or it cannot be loaded, a colored square with the first character of the company name is shown instead (a leading "株式会社", "有限会社", "合同会社" or "（株）" is skipped; for example, "株式会社ソラネクス" shows "ソ"). The same company name always gets the same color.
- **Source icon**: when the source is OfferBox or TechOffer, a small icon of that site is shown, and hovering over it shows the site name; other sources are shown as a small text label; nothing is shown when there is no source.
- **Badges**: up to three badges may appear below the company name, each only when its count is greater than 0:

| Badge | Meaning | Explanation shown on hover | When clicked |
|---|---|---|---|
| "New messages 2" (blue) | The number of unread company messages synced from the job site | "2 unread messages" | Opens the "Messages" tab of this company's details page |
| "New mail 1" (blue) | The number of unread mails assigned to this company | "1 unread mails" | Opens the "Mail" tab of the details page |
| "To-dos 5" (orange) | The number of unconfirmed to-dos in the AI analysis plus undecided schedule candidates | "5 to-dos or schedules of the AI analysis not dealt with yet" | Opens the "AI analysis" tab of the details page |

![Company column: logo (a first-character square when there is no logo), source icon and badges](images/guide/ch08-company-cell.png)

![Hovering over a badge shows an explanation](images/guide/ch08-unread-tip.png)

Once you mark the messages / mails as read and deal with the to-dos and schedules on the details page, the matching badges disappear when you return to the list.

#### Schedule column

This column lists all of this company's schedules in the calendar that **have not ended and are not marked as done** (including ones in progress), in order of start time from earliest to latest. Schedules of the type "Deadline" are not shown here.

Each line has three parts:

- A small dot whose color shows the schedule type (the same colors as on the calendar page).
- The time: today's schedules (and ones that have started but not ended) show "Today 14:00", tomorrow's show "Tomorrow 14:00", and later ones show "12/08 13:00". For all-day schedules the time part shows "All day", and for schedules timed as a deadline it shows "Due". The time is red for today and tomorrow, and orange for 2–3 days ahead.
- The schedule title. Long titles are cut off.

Hovering over a line shows the full information: type, date and time, title and place.

![Schedule column: one line per schedule](images/guide/ch08-schedule-cell.png)

![Hovering over a schedule shows the full information](images/guide/ch08-schedule-tip.png)

#### Company type column: changing the company type directly

1. Click the drop-down in this column.

   ![Changing the company type directly in the list](images/guide/ch08-interest-dropdown.png)

2. Choose "—" (not set), "Dream", "Watching" or "Practice".
3. It is saved as soon as you choose; you do not need to click anything else, and no notification appears. A drop-down with a value set takes on the matching color (Dream is red, Watching is orange, Practice is blue).

   ![After you set it, the drop-down takes on the matching color](images/guide/ch08-interest-set.png)

If you are currently filtering by company type and change a row to a different type, that row disappears from the list immediately (because it no longer matches the filter). If saving fails, the original value is restored and an error message appears in the lower-right corner.

#### Research column: score and the "Research" button

Company research is a feature in which AI investigates a company online and gives it a score from 0 to 100; you need to set up AI in the settings first. This column shows different things depending on the situation:

| Shown | Meaning |
|---|---|
| A number | The company's research score. If you entered a "Most wanted company" in the settings and it already has a score, this shows the score converted so that company equals 100 (it can exceed 100), and hovering over it shows "Raw score 72". The color of the number depends on the raw score: green for 80 and above, blue for 65–79, orange for 50–64, red below 50. |
| A red "Dispatch" badge | Research judged the company to be a dispatch / SES type that places staff at client sites. It is shown to the left of the score. Hovering over it shows "Research judged this as dispatch / SES (staffed at the client site)". |
| **Research** button | No score yet. |
| "Researching…" | The company is being researched. |
| "Queued #2" | Added to the queue; other companies ahead of it are being researched, and the number is its place in the queue. |

![Research column: score, "Dispatch" badge and "Research" button](images/guide/ch08-research-cell.png)

**Starting research from the list**

1. Click **Research** in the row you want to research.

   ![Click the "Research" button in the row](images/guide/ch08-research-button.png)

2. The button changes to "Researching…"; if another company is already being researched, it changes to "Queued #1", "Queued #2" and so on.

   ![Clicking several companies in a row puts them in a queue](images/guide/ch08-research-queue.png)

3. You can click **Research** for several companies in a row. They form a queue and are **researched one by one in order**, not at the same time. Each one takes some time, so please be patient.
4. Each time a company is finished, the list refreshes automatically and the score appears in that row.
5. When the whole queue is finished, "Research complete, 3 companies" appears in the lower-right corner. If any failed, "Research finished, 1 failed: company name: reason" appears instead (only the reason for the first failure is shown).

   ![The notification when the research queue is finished](images/guide/ch08-research-done.png)

   ![The notification when research fails](images/guide/ch08-research-failed.png)

Additional notes:

- The same company is never queued twice. Several offers with the same company name share one research report, so when one of them is finished, the other rows show the score too.
- If the failure is because AI is not set up properly (no API key entered, or ChatGPT not logged in or the login has expired), the remaining companies in the queue are all cancelled; set up AI in the settings first.
- Research runs in the app's background and continues even if you leave this page; when you come back to the list page, you can see the current queue status. However, the notification in the lower-right corner when it ends appears only if you stay on the list page.
- For companies that already have a score, this column no longer shows the button. To research again, use the "Company research" tab on the details page ([Chapter 9 Offer detail page](#9-offer-detail-page)).
- When "Auto company research" is turned on in the settings, new offers are queued automatically, so you do not need to click.

---

## 9. Offer detail page

Every offer (one invitation from one company) has its own detail page. The company's basic information, how far the selection process has gone, schedules, chat messages, mail, reference images and videos, and your own notes are all gathered on this one page.

![The whole offer detail page](images/guide/ch09-overview-full.png)

### 9-1. Opening the page and its layout

#### Opening the detail page

There are several ways:

- Open **Offer list** in the left menu and click any row in the list.
- After you add an offer by hand with **New offer** and save it, you are taken to that offer's detail page automatically.
- On the calendar page, click the company name on a schedule card to open the "Schedule" tab of that company's detail page directly.
- Clicking a "Schedule reminder" desktop notification on your computer also opens the "Schedule" tab of the matching company.

![Click any row in the offer list to open its detail page](images/guide/ch09-open-from-list.png)

While the page opens, "Loading…" appears briefly in the middle. If the offer has already been deleted (for example, you used an old bookmark), the red message "Offer not found" appears in the bottom-right corner and you are taken back to the offer list.

![The message shown when opening a deleted offer](images/guide/ch09-open-not-found.png)

#### Page layout from top to bottom

| Area | Contents |
|---|---|
| Back link | **← Back to list** in the top-left corner takes you back to the offer list. |
| Header | Company logo, company name, current status, position, source, and a row of buttons (usually on the right; when the position is long they wrap onto a line below the company name). |
| Status bar | A four-step progress bar (Reviewing / In selection / On hold / Offered) with a button on the right for advancing the status. |
| Job site reply card | Appears only when the offer came from OfferBox / TechOffer and the site is still waiting for your answer (or you have just answered), or when the offer is already approved (承認済み) on OfferBox. See "Accepting or declining an offer on the job site". |
| Tab navigation | 9 tabs in total: Overview, Schedule, Company research, ES, AI analysis, Messages, Mail, Images / Videos, Notes ("Images / Videos" is one tab). |
| Tab content | The content of the selected tab. |

![The five fixed areas of the detail page, from top to bottom](images/guide/ch09-page-structure.png)

> [!TIP]
> Each tab has its own URL (for example, the Schedule tab is `http://localhost:10010/offers/12/schedule`), so you can bookmark it and open that tab directly next time. Switching between tabs does not add to the browser history, so the browser's "Back" takes you to the page you were on before you opened the detail page, not to the previous tab.

### 9-2. Header information and buttons

![The detail page header](images/guide/ch09-header.png)

#### Left side: which company this is

| Element | Description |
|---|---|
| Company logo | Offers synced from a job site show the company logo. If there is no logo (or it fails to load), a colored square with a letter is shown instead. The letter is the first character of the company name (skipping a leading "株式会社", "有限会社", "合同会社" or "（株）"), and the same company always gets the same color. |
| Company name | If the offer has an "Offer link", the company name is clickable: hovering shows "Open original offer", and clicking opens the original page on the job site in a new tab. Without a link it is plain text. |
| Status tag | The small colored tag to the right of the company name shows the current selection status (such as "Reviewing" or "In selection"). |
| Position · Source | The line below the company name. If no position is set, it shows "No position set". If the source is OfferBox / TechOffer, the site icon is shown; other sources are shown as a text tag. |

![The header without a logo or a position](images/guide/ch09-header-letter-logo.png)

#### Right side: a row of buttons

These buttons are usually on the right side of the header; when the position is long, the whole row may wrap onto a line below the company name.

| Button | What it does |
|---|---|
| **Prepare questions** | Opens the "Questions to ask" page showing only this company's questions. If you have already written questions just for this company, the button shows how many. See [Chapter 15 Questions to ask](#15-questions-to-ask) |
| Company type dropdown | Options are "No type", "Dream", "Watching" and "Practice". Your choice is saved immediately and "Company type updated" appears in the bottom-right corner. Once set, the dropdown takes on the matching color. You can filter by company type in the offer list. |
| **Mark as declined** | Changes the status in this app to "Declined" (you chose not to go). Shown only while the offer is still active. |
| **Rejected** | Changes the status to "Rejected" (the company did not hire you). Shown only while the offer is still active. |
| **End** | Changes the status to "Closed" (no longer pursued for some other reason). Shown only while the offer is still active. |
| **Delete** | Red button that deletes the whole offer. Always shown. |

![Choosing a company type saves it immediately](images/guide/ch09-header-interest-toast.png)

> [!NOTE]
> The header has no separate "Edit" button. To change the company name, position, monthly pay and other basic information, click ✎ in the top-right corner of the "Basic info" card on the "Overview" tab; the interest rating (★) is also set on that card.

> [!IMPORTANT]
> **Mark as declined** in the header only changes the record in this app. It does not notify the company and does nothing on OfferBox / TechOffer. To actually turn the offer down on the job site, use **Decline** on the reply card; see "Accepting or declining an offer on the job site".

#### Deleting an offer

1. Click **Delete** on the right side of the header.

   ![The Delete button is at the far right of the header](images/guide/ch09-delete-button.png)

2. A confirmation box titled "Delete offer" appears, reading "Delete "company name"? Its schedules, this company's version of the ES and other records are deleted with it (the base ES is not affected). This cannot be undone."

   ![The confirmation box for deleting an offer](images/guide/ch09-delete-confirm.png)

3. Click **Delete** to confirm (clicking **Cancel**, the ✕ in the top-right corner, pressing Esc or clicking outside the box all cancel).
4. "Deleted" appears in the bottom-right corner and you return to the offer list.

   ![Back in the offer list after deleting](images/guide/ch09-delete-done.png)

> [!CAUTION]
> A deleted offer cannot be restored. The following are deleted together with the offer: the progress log, schedules, messages and job postings synced from the sites, AI analysis results, uploaded images / videos / audio (with their AI analyses and groups), questions to ask written for this company, this company's company version of the ES, and this company's unsent drafts and scheduled sends. If calendar sync is connected, these schedules also disappear from your calendar.
> The following are not deleted: mail already assigned to this company (it simply no longer belongs to any company), the base ES, and company research reports.
> If you just don't want to follow this company any more, use **Mark as declined** or **End** to change the status instead of deleting.

### 9-3. Selection status

#### All statuses at a glance

Statuses fall into two groups: "Active" and ended.

| Status | Group | Meaning |
|---|---|---|
| Reviewing | Active | You just received the offer and are still deciding whether to take it up. New offers start with this status. |
| In selection | Active | You have entered the selection process (info sessions, casual talks, ES (entry sheet), interviews, etc.). |
| On hold | Active | Put aside for now; you can switch back to "In selection" at any time. |
| Offered | Active | You received a naitei (informal job offer). |
| Accepted | Ended | You accepted the naitei and decided to join. Set it with **Next: Accepted →** on the right of the status bar while the status is "Offered". |
| Declined | Ended | You declined / turned down this offer yourself. |
| Rejected | Ended | The company did not hire you. |
| Closed | Ended | Ended for some other reason. |

#### Reading the status bar

The status bar always shows four steps: Reviewing → In selection → On hold → Offered.

- The step for the current status is highlighted with a background color.
- Steps before the current status show "✓".
- When the offer is "Declined", "Rejected" or "Closed" (or "Accepted"), a fifth step showing that ended status is added at the end of the bar, and all four earlier steps show "✓" (even if some of them were never actually passed through).

![The status bar when the status is "In selection"](images/guide/ch09-stepper-interviewing.png)

![A fifth step appears once the offer has ended](images/guide/ch09-stepper-final.png)

#### Advancing with the "Next" button

The blue button on the right of the status bar names the status it will move to. Sometimes there is also a switch button to its left:

| Current status | Blue button | Switch button on the left |
|---|---|---|
| Reviewing | **Next: In selection →** | None |
| In selection | **Next: Offered →** | **Switch to "On hold"** |
| On hold | **Next: Offered →** | **Switch to "In selection"** |
| Offered | **Next: Accepted →** | None |
| Any ended status | None | None |

In other words, "On hold" is not a required step: clicking "Next" from "In selection" goes straight to "Offered". After "Offered", "Next" leads to "Accepted", and advancing to it ends the offer ("Accepted" is also an ended status and cannot be undone).

Steps:

1. Click **Next: In selection →** (or another "Next" button).

   ![The "Next" button when the status is "Reviewing"](images/guide/ch09-status-next-button.png)

2. A confirmation box titled "Advance status" appears, reading "Advance status to "In selection"? You cannot go back after advancing."

   ![The confirmation box before advancing the status](images/guide/ch09-status-advance-confirm.png)

3. Click **Advance** to confirm, or **Cancel** to give up.
4. After you confirm, "Status updated to "In selection"" appears in the bottom-right corner, the status bar and the status tag in the header update immediately, and a "Status change" entry is added to the "Progress log".

   ![Everything on the page updates after advancing](images/guide/ch09-status-advanced.png)

#### Accepting a naitei (Accepted)

When you decide to accept a naitei and join that company, advance the status to "Accepted":

1. On the detail page of an offer whose status is "Offered", click **Next: Accepted →** on the right of the status bar.

   ![The "Next: Accepted →" button when the status is "Naitei"](images/guide/ch09-status-accept-button.png)

2. A confirmation box titled "Advance status" appears: "Advance status to "Accepted"? You cannot go back after advancing."
3. Click **Advance** to confirm. "Status updated to "Accepted"" appears in the bottom-right corner, a fifth step "Accepted" is added at the end of the status bar, and the three buttons **Decline**, **Rejected** and **End** in the header disappear.

"Accepted" is an ended status and, like "Declined" and the others, cannot be undone; the difference is that this company's schedules still appear on the Calendar page and in reminders. In the Offer list, "Accepted" offers are also shown under the default "Active" filter.

#### Switching between In selection and On hold

"In selection" and "On hold" can be switched back and forth. This is the only case where you can "go back":

1. When the status is "In selection", click **Switch to "On hold"**; when it is "On hold", click **Switch to "In selection"**.
2. No confirmation box appears and the change takes effect immediately. "Status updated to "On hold"" (or "In selection") appears in the bottom-right corner. A "Status change" entry is also added to the progress log.

   ![The status bar after switching to "On hold"](images/guide/ch09-status-onhold.png)

#### Ending an offer: Decline, Rejected, End

As long as the offer is still active (Reviewing / In selection / On hold / Offered), these three buttons are on the right side of the header:

1. Click **Mark as declined**, **Rejected** or **End**.

   ![The three buttons for ending an offer](images/guide/ch09-status-end-buttons.png)

2. The same "Advance status" confirmation box appears, for example "Advance status to "Declined"? You cannot go back after advancing."

   ![The confirmation box before ending an offer](images/guide/ch09-status-end-confirm.png)

3. Click **Advance** to confirm. "Status updated to "Declined"" appears in the bottom-right corner.

After you confirm:

- The status changes to the matching ended status, and the button on the right of the status bar and these three header buttons all disappear (the header keeps only "Prepare questions", the company type dropdown and "Delete").
- This company's schedules no longer appear on the calendar page and no longer trigger reminders (you can still see them on this page's "Schedule" tab).
- This company's "Reply deadline" is no longer shown on the calendar either.

![The header and status bar after the offer has ended](images/guide/ch09-status-ended.png)

> [!WARNING]
> Ended statuses cannot be undone. Once the status is "Accepted", "Declined", "Rejected" or "Closed", you cannot change it back to an active status, nor switch to a different ended status. If you clicked the wrong one, the only way out is to delete the offer and add it again. Take "You cannot go back after advancing" in the confirmation box seriously.

#### Status only moves forward

- The status can only move forward along Reviewing → In selection → On hold → Offered → Accepted; the only exception is switching back and forth between "In selection" and "On hold".
- For example, once you reach "Offered", you cannot go back to "In selection".
- The page only offers the buttons that are allowed, so you will not see error messages in normal use.

#### When the status changes automatically

Besides clicking the buttons yourself, the status also changes in these cases:

- When syncing from OfferBox / TechOffer, if the status on the site has changed and you have not changed this offer's status by hand, the local status follows it forward (never backward). See [7-1 Syncing from a job site (OfferBox / TechOffer)](#7-1-syncing-from-a-job-site-offerbox--techoffer)
- After you successfully approve the offer on the site with the reply card on the detail page: if the status was "Reviewing", it becomes "In selection" automatically.
- After you successfully decline with the reply card on the detail page: it becomes "Declined" automatically (an offer already in an ended status stays as it is).

#### How progress log entries are created

Every time the status changes, an entry is added automatically to the "Progress log" on the right side of the "Overview" tab:

- The type is shown as "Status change".
- The text is a sentence like "Status: Reviewing → In selection".
- The time is when you clicked the button.

A newly added offer also has a first entry, "Offer added (Reviewing)".

![Status changes are written to the progress log automatically](images/guide/ch09-status-events.png)

> [!NOTE]
> Every entry in the progress log can be deleted (see the "Overview tab" section), but deleting a "Status change" entry only removes that line; it does not change the status back.

### 9-4. Tabs at a glance

Below the status bar is a row of tabs; click one to switch. The current tab has a blue underline under its name. A number or a dot may appear to the right of a tab name:

| Tab | Purpose | Number / mark on the tab |
|---|---|---|
| Overview | Basic info, Company My Page, next action, job postings, progress log. Shown by default when the detail page opens. | Gray number: number of progress log entries. |
| Schedule | A timeline of this company's interviews, info sessions, deadlines and other schedules; you can add and edit them. | Gray number: schedules from today onward that are not marked as done. |
| Company research | Lets the AI research this company online and score it. See [10-2 Company research](#10-2-company-research) | None. |
| ES | The company-specific version of your ES (entry sheet) prepared for this company. See [14-8 Creating a company version on the offer detail page](#14-8-creating-a-company-version-on-the-offer-detail-page) | Gray number: number of ES versions linked to this company. |
| AI analysis | To-dos and schedules the AI sorted out after reading this company's messages and mail together. See [10-3 AI analysis](#10-3-ai-analysis) | Blue number: to-dos not yet confirmed plus schedules not yet decided (hovering shows "To-dos and dates still to confirm"). |
| Messages | In-site messages synced from OfferBox / TechOffer. See [10-4 Messages tab](#10-4-messages-tab) | Gray number: total messages; blue number: unread (hovering shows "Unread messages"). |
| Mail | Gmail mail assigned to this company. See [11-6 Mail in the offer details](#11-6-mail-in-the-offer-details) | Gray number: total mail; blue number: unread (hovering shows "Unread mail"). |
| Images / Videos | Stores screenshots, reference images, info session recordings and audio recordings related to this company; they can be grouped, and videos and audio can be handed to the AI for analysis. | Gray number: total files. |
| Notes | Free-form notes. | A small blue dot appears once notes have been saved. |

Numbers are not shown when the count is 0. If the window is narrow and the tabs don't fit on one line, you can scroll the row of tabs left and right.

![Numbers and dots on the tab navigation](images/guide/ch09-tabs-nav.png)

When the "Messages" tab has no messages yet, it shows "No messages yet. They appear here after syncing from OfferBox / TechOffer".

![The "Messages" tab with no messages](images/guide/ch09-tab-messages-empty.png)

### 9-5. Overview tab

The Overview tab has two columns (stacked vertically when the window is narrow). The left column holds several cards; the right column is the "Progress log".

![The two columns of the Overview tab](images/guide/ch09-overview-tab.png)

#### "Basic info" card

Items shown:

| Item | Description |
|---|---|
| Source | Where the offer came from (OfferBox, TechOffer or text you entered yourself). |
| Monthly pay | Shown in thousands of yen, e.g. "¥265K–¥290K". With only a minimum it shows "¥265K〜"; with only a maximum, "〜¥290K"; when the minimum and maximum are the same, just one number; with neither, "—". |
| Location | Work location. |
| Work style | Remote / Hybrid / On-site. |
| Contact | HR or the recruiter. |
| Received | The date you received the offer. |
| Reply by | Shown as "date (3 days left)", "date (Today)" or "date (2 days ago)". |
| Created | When this offer was created in this app. |
| Updated | When it was last changed. |

Items that are not filled in show "—". If you entered tags, they are shown as small tags at the bottom of the card.

![The "Basic info" card](images/guide/ch09-basics-card.png)

There are two things in the top-right corner of the card:

- Five stars (interest rating): click the Nth star for N stars; it is saved immediately (no message). Clicking the current number of stars again clears it. Hovering shows "Interest 3/5". You can sort by interest in the offer list.
- The ✎ button (hovering shows "Edit"): turns the card into an editable form.

![The interest rating and the edit button](images/guide/ch09-basics-stars.png)

To edit the basic information:

1. Click ✎ in the top-right corner of the card.
2. The card turns into a form (✎ disappears for the moment; the stars can still be clicked). You can change these fields:

   | Field | Description |
   |---|---|
   | Company | Required (marked with a red asterisk). |
   | Position | Placeholder text "e.g. Backend Engineer". |
   | Source | Type freely, or pick "TechOffer" or "OfferBox" from the suggestions. If you clear it and save, the source is recorded as "Other". |
   | Offer link | The URL of this offer on the job site (the input shows the hint `https://`). Once filled in, the company name in the header becomes clickable. |
   | Minimum monthly pay (JPY) | Enter a number in yen; placeholder text "e.g. 250000". |
   | Maximum monthly pay (JPY) | Same as above. |
   | Work location | Placeholder text "e.g. Tokyo". |
   | Work style | Dropdown: Undecided / Remote / Hybrid / On-site. |
   | Received date | Pick a date in the date picker. |
   | Reply deadline | Pick a date in the date picker. |
   | Contact | Placeholder text "HR / recruiter". |
   | Tags (comma separated) | Separate multiple tags with commas; placeholder text "Go, SaaS, foreign-owned". The full-width comma "，" and "、" also work. |

   ![The form for editing basic information](images/guide/ch09-basics-edit-form.png)

3. Click **Save**. "Saved" appears in the bottom-right corner and the card goes back to display mode. Click **Cancel** to discard your changes.

   ![After saving the basic information](images/guide/ch09-basics-saved.png)

Messages shown when saving fails:

- Company left empty: "Please enter the company name".
- Minimum monthly pay higher than the maximum: "Minimum monthly salary cannot be higher than the maximum".

![The message shown when the monthly pay values are reversed](images/guide/ch09-basics-salary-error.png)

> [!TIP]
> How to use the date picker (the same everywhere on this page): click the input to open a month calendar and click a day to select it; click the year and month at the top to switch to choosing by month; the left and right arrows change the month; "Today" at the bottom picks today, and once a date is selected there is also "Clear" to empty it.

![The date picker](images/guide/ch09-datepicker.png)

#### "Company My Page" card

Many Japanese companies ask you to register an account on their own recruiting site (マイページ, "My Page"). This card lets you note down the login details so you don't forget them.

| Item | Description |
|---|---|
| URL | The login URL of the My Page. Once filled in, it is shown as a link (with ↗ at the end) that opens in a new tab. |
| Account | The ID or email used to log in. |
| Password | The login password. It is normally shown as "••••••••", with a **Show password** button next to it; click it to reveal the password, and the button changes to **Hide password**; click it again to go back to dots. It goes back to dots automatically when you switch to another offer. |

Items that are not filled in show "—".

![The "Company My Page" card](images/guide/ch09-mypage-card.png)

To edit:

1. Click ✎ in the top-right corner of the card.
2. Fill in "URL", "Account" and "Password". The URL must be complete and start with `https://` or `http://`; otherwise the browser reports an invalid format and won't let you save. The account and password can each be up to 200 characters. The "Password" box has an eye icon on its right; click it to show or hide the password you typed.

   ![Editing the Company My Page login details](images/guide/ch09-mypage-edit.png)

3. Click **Save** ("Saved" appears) or **Cancel**.

When the AI analysis finds My Page login details in a message or mail, you can also fill them into this card from the "AI analysis" tab. See [10-3 AI analysis](#10-3-ai-analysis)

> [!CAUTION]
> Although the password here is shown as dots on the page by default, it is still stored as-is, unencrypted, in the database on this computer. Don't enter it on a shared computer.

#### "Next action" card and the "Progress log" form

The "Next action" is a reminder you write for yourself: what to do next for this company. Each offer has only one next action at a time. As long as the offer is active, it also appears under "Next actions" on the Overview (dashboard) page. See [Chapter 13 Overview (dashboard)](#13-overview-dashboard)

You fill it in with the form at the top of the "Progress log" card in the right column:

| Field | Description |
|---|---|
| Type | Type any text (up to 50 characters), or open the suggestions and pick one: Message, Casual talk, Interview, Test / coding test, Offer notice, Note, ES, Aptitude test, Info session, plus types you used before for this company. Can be left empty. |
| Title | Required; what you need to do. |
| Date | The day you plan to do it. Defaults to today and can be cleared. |
| Note | Additional details; can be left empty. |

![The form for the next action](images/guide/ch09-next-form.png)

To add a next action:

1. When there is no next action yet, the card in the left column shows "Nothing yet. Write down what to do next". Click **+ Add next step** on the card and the cursor jumps to the "Title" field of the form in the right column (you can also fill in the right column directly).

   ![The card when there is no next action yet](images/guide/ch09-next-empty.png)

2. Fill in the type, title, date and note.

   ![Click "Save" once the form is filled in](images/guide/ch09-next-filled-form.png)

3. Click **Save**.
4. "Next action saved" appears in the bottom-right corner and the form is cleared. The card in the left column shows what you entered (type tag, title, date, note), and an entry is added to the progress log below.

   ![The card and the progress log update together after saving](images/guide/ch09-next-saved.png)

If you click Save without a title, you see "Please enter a title".

To change or complete the next action:

- Click ✎ on the card: the current content is filled back into the form in the right column; edit it and click **Save**. Saving replaces the old next action and adds another entry to the progress log (no duplicate is added if nothing changed at all).
- Click **✓ Done**: the next action is cleared, "Done. Next step cleared" appears, and a "Done: …" entry is added to the progress log.
- If there is already a next action, filling in a new one in the right-column form and saving it also replaces the old one (the old one is not recorded as "Done").

![After completing the next action](images/guide/ch09-next-done.png)

> [!NOTE]
> The time shown on this progress log entry is when you clicked "Save", not the "Date" you picked in the form. The name in the top-left corner of the entry is the "Type" you entered; without a type it shows "Next action".

#### "Upcoming schedule" card

Appears only when this company has schedules from today onward that are not marked as done. It shows up to the 3 nearest ones, each as "date time, type, title". Clicking this card takes you to the "Schedule" tab.

![The "Upcoming schedule" card](images/guide/ch09-upcoming-card.png)

#### "Job postings" card

Appears only when this company's 募集要項 (job posting details) were read while syncing from OfferBox / TechOffer; offers added by hand don't have this card. The number to the right of the title is the number of positions.

- Each row is one position: the position title on the left ("(untitled)" if there is none) and the monthly pay on the right (for example "¥290K/mo", or "—" if none). Higher pay comes first.
- Click a row to expand its details: a summary of the posting text, "Published date · Fetched date" (the publication date on the site and the date this app read it), and the **Open original page ↗** link (only when the original URL is known; it opens the original page on the site in a new tab).
- Click again to collapse. Only one row is expanded at a time.

Job postings can only be viewed, not edited here.

![The "Job postings" card with expanded details](images/guide/ch09-postings-card.png)

#### "Entry sheets" card

Appears only when ES versions are already linked to this company. The number to the right of the title is the number of versions. Each row shows the status (Draft / Submitted / Passed / Failed), "sheet name · version name" and the deadline (if any). Click any row to go to the "ES" tab. See [14-8 Creating a company version on the offer detail page](#14-8-creating-a-company-version-on-the-offer-detail-page)

![The "Entry sheets" card](images/guide/ch09-es-card.png)

#### "Progress log" card

The progress log in the right column is a timeline of everything that happened with this company. The number to the right of the title is the total number of entries; the newest is at the top.

Each entry has a type name, a time and a one-line text, plus the note if there is one. Entries whose time is in the future (such as an interview that hasn't happened yet) have an orange dot and the word "Upcoming".

![The "Progress log" timeline](images/guide/ch09-events-card.png)

You can't write an entry by hand here: the form at the top saves the "Next action", and all other entries are generated automatically, from these sources:

| When it is created | Entry text |
|---|---|
| New offer | "Offer added (Reviewing)". The time is the "Received date"; without a received date, the moment it was created. |
| Status change | "Status: Reviewing → In selection" |
| Saving a next action | The title you entered (the type name shows the type you entered) |
| Completing a next action | "Done: title" |
| Adding a schedule | "Schedule: title". The time is the schedule's start time and the note is the schedule's note. If you later edit the schedule, the entry is updated; if you delete the schedule, the entry is deleted too. |
| Approving an offer on the job site | "Offer accepted on OfferBox". Any message you attached is shown in the note. |
| Declining an offer on the job site | "Offer declined on OfferBox (reason)". The reason in parentheses is shown in the interface language (older entries still use the original Japanese wording from the site's form); the decline details you wrote are shown in the note. |
| Withdrawing from an approved offer on OfferBox | "Accepted offer withdrawn on OfferBox (reason)". The message sent to the company is shown in the note. |
| Syncing, sending mail or messages, etc. | Written by the respective feature. See [7-1 Syncing from a job site (OfferBox / TechOffer)](#7-1-syncing-from-a-job-site-offerbox--techoffer) See [11-6 Mail in the offer details](#11-6-mail-in-the-offer-details) |

For entries that come from schedules, the type name follows the schedule type: Interview shows "Interview"; Casual talk and Info session show "Casual talk"; Test and Aptitude test show "Test / coding test"; Internship, Deadline and Other show "Note".

To delete an entry:

1. Move the mouse over the entry and ✕ appears on the right.

   ![✕ appears only when you hover over an entry](images/guide/ch09-event-delete-hover.png)

2. Click ✕ and a confirmation box titled "Delete entry" appears: "Delete this entry? This cannot be undone."

   ![The confirmation box for deleting a progress log entry](images/guide/ch09-event-delete-confirm.png)

3. Click **Delete**. The entry disappears from the timeline immediately (no message).

Deleting an entry only removes that line from the timeline; it does not undo the corresponding action (it neither changes the status back nor deletes the schedule itself). Deleted entries cannot be restored; once the entry for a schedule has been deleted, editing that schedule later will not recreate it.

### 9-6. Schedule tab

The Schedule tab lists all of this company's schedules on a vertical timeline, from oldest to newest.

![The timeline on the Schedule tab](images/guide/ch09-schedule-tab.png)

#### Reading the timeline

- A horizontal blue "Now" marker separates the schedules that have already started from those that haven't. When there are no schedules at all, the timeline shows only the "Now" marker and "Add schedule".
- To the left of each schedule are the date (month/day) and the day of the week. For schedules that haven't ended yet and are within 7 days, orange text shows "Today", "Tomorrow" or "In 3 days".
- The color of the dot in the middle indicates the schedule type.
- The card on the right shows:
  - The type tag and the title.
  - 🕒 Date and time: for example "10:00–11:00"; with only a start time, "10:00"; all-day schedules show "All day"; deadline schedules show "Due"; schedules spanning several days include the end date.
  - 📍 Location (only if filled in).
  - 🔗 **Open link** (only if a link is filled in; it opens in a new tab and does not open the editor).
  - ⏰ The reminder setting (for example "⏰ 1 h before", or "⏰ No reminder" if you chose no reminder), shown only while the schedule hasn't ended.
  - The bottom line is the note (one line only; long notes are cut off, and hovering shows the full text).
- Schedules that have ended or are marked as done are faded and their dot becomes hollow; schedules marked as done have their title struck through.
- At the bottom of the timeline is a dashed **Add schedule** box.

![The information on a schedule card](images/guide/ch09-schedule-card-detail.png)

![The Schedule tab with no schedules yet](images/guide/ch09-schedule-empty.png)

#### Adding a schedule

1. Click **Add schedule** at the bottom of the timeline. The "Add schedule" dialog opens.

   ![The "Add schedule" dialog](images/guide/ch09-schedule-add-dialog.png)

2. Fill in these fields:

   | Field | Description |
   |---|---|
   | Type | Click one: Interview (default), Casual talk, Info session, Test, Aptitude test, Internship, Deadline, Other. The type determines the color of the schedule on the timeline and the calendar. When you choose "Deadline", the "Kind" below switches to "Deadline" automatically. |
   | Kind | Click one: "Timed" (default; has a specific start and end time), "All day" (date only, no time of day), "Deadline" (something to finish by a certain day; just one date). |
   | Title | For example "First interview". If left empty, the type name is used as the title (such as "Interview"). Up to 300 characters. |
   | Start | Required. The date defaults to today and the time to the next full hour (for example, if it is 14:20 now, the default is 15:00). "All day" has only a date. For "Deadline" this field is called "Due" and also has only a date. |
   | End | Optional. "Timed" lets you enter an end date and time; leaving the end time empty means there is no end time. "All day" has only an end date; choosing a date later than the start makes it span several days. The end date cannot be before the start date. "Deadline" has no such field. |
   | Location | For in-person events, write the address or venue; for online ones, you can write the name of the meeting platform. Up to 300 characters. Not shown by default for "Deadline". |
   | Reminder | Dropdown: No reminder, At start, 10 min before, 30 min before, 1 h before (default), 3 h before, 1 days before, 3 days before. |
   | Meeting link | The meeting URL of an online interview, etc. Up to 1000 characters. Once filled in, "Open link" appears on the schedule card. For "Deadline" this field is called "Link" (for example, the URL for submitting documents). |
   | Notes | Things to prepare, points to note, etc. Up to 5000 characters. |

   ![A filled-in timed schedule, with "Saved automatically" at the bottom](images/guide/ch09-schedule-form-filled.png)

   ![An all-day schedule has dates only](images/guide/ch09-schedule-form-allday.png)

   ![The form for a deadline schedule](images/guide/ch09-schedule-form-due.png)

3. You don't need to click Save. The dialog has **no Save button**: about half a second after each change, it saves automatically, and the bottom of the dialog shows "Saving…" and then "Saved automatically". A new schedule is actually created only when you first change any field.
4. When you are done, click ✕ in the top-right corner (or press Esc, or click outside the dialog) to close it. If there are changes not yet saved when you close it, they are saved before it closes.

   ![The new schedule appears on the timeline](images/guide/ch09-schedule-added.png)

Some automatic behaviors and limits to know:

- If you open "Add schedule" and close it without changing anything, no schedule is created.
- When you change the start date, the end date moves by the same number of days, so a schedule within one day won't turn into a multi-day one because you changed the date.
- When something is wrong, nothing is saved, and the bottom of the dialog explains why in red: "Please enter the start time of day" (a timed schedule without a start time), "The end cannot be before the start". Once you fix it, it saves automatically. If you close the dialog while the red text is showing, the faulty change is not saved.
- If a field exceeds its character limit, a red message pops up in the bottom-right corner (such as "Invalid value for “title”"), and that change is not saved; once you shorten it, it saves again automatically.
- After the first successful automatic save, a red **Delete** appears at the bottom left of the dialog and **✓ Mark as done** at the bottom right.

![Red text at the bottom when something is wrong](images/guide/ch09-schedule-form-error.png)

#### Editing a schedule

1. Click a schedule's card on the timeline. The "Edit schedule" dialog opens.

   ![The "Edit schedule" dialog](images/guide/ch09-schedule-edit-dialog.png)

2. Change any field directly; it is saved automatically in the same way.
3. Close the dialog. The timeline is re-sorted by the new time, and the corresponding "Schedule: title" entry in the progress log is updated too.

#### Marking as done and undoing

1. Open the schedule's edit dialog.
2. Click **✓ Mark as done** in the bottom-right corner. The button changes to a green **✓ Mark as not done** (there is no other message).

   ![How the button changes after marking as done](images/guide/ch09-schedule-done-button.png)

3. Close the dialog.

After marking it as done:

- The schedule is faded on the timeline and its title is struck through.
- It no longer counts toward the number on the "Schedule" tab and no longer appears in the "Upcoming schedule" card on the Overview tab.
- It no longer triggers reminders.

![A schedule marked as done](images/guide/ch09-schedule-done-row.png)

To undo, open the dialog again and click **✓ Mark as not done**.

#### Deleting a schedule

1. Open the schedule's edit dialog.
2. Click the red **Delete** in the bottom-left corner.
3. A confirmation box titled "Delete schedule" appears: "Delete the schedule "title"?" Click **Delete** to confirm.

   ![The confirmation box for deleting a schedule](images/guide/ch09-schedule-delete-confirm.png)

4. "Schedule deleted" appears in the bottom-right corner and the dialog closes. The corresponding "Schedule: title" entry in the progress log is deleted too.

A deleted schedule cannot be restored.

#### Extracting schedules from messages and mail

If you'd rather not type them in, you can have the AI read this company's messages and mail, find interviews, info sessions, deadlines and so on, and add them to the schedule after you confirm them. This feature is on the "AI analysis" tab. See [10-3 AI analysis](#10-3-ai-analysis)

Schedules added this way are exactly the same as ones added by hand: they appear on this tab's timeline and can be edited, marked as done and deleted as usual. The Schedule tab itself has no "paste some text and let the AI parse it" entry point.

#### Where schedules appear

Once you add a schedule, it appears in all of these places:

| Location | How it shows |
|---|---|
| This page's "Schedule" tab | A card on the timeline; if the schedule is today or later, the number on the tab goes up by one. |
| This page's "Overview" tab | The "Upcoming schedule" card (nearest 3); a "Schedule: title" entry in the progress log in the right column, marked "Upcoming" until it is due. |
| Offer list | The "Schedule" column of this company's row lists all schedules that haven't ended (except those of type "Deadline"). See [Chapter 8 Offer list](#8-offer-list) |
| Overview (dashboard) page | "Upcoming schedule" (schedules that are not done, whose offer has not ended and that have not passed yet; up to 8). See [Chapter 13 Overview (dashboard)](#13-overview-dashboard) |
| Calendar page | A schedule on the matching date; you can also edit it directly on the calendar page. See [Chapter 12 Calendar and reminders](#12-calendar-and-reminders) |
| Reminders | At the reminder time, a message "⏰ company name "title" …" pops up in the bottom-right corner of the app page (it stays for about 12 seconds); with desktop notifications turned on, a computer notification titled "Schedule reminder" also appears, and clicking it opens this company's "Schedule" tab. See [Chapter 12 Calendar and reminders](#12-calendar-and-reminders) |

![The message in the bottom-right corner of the page at the reminder time](images/guide/ch09-schedule-reminder-toast.png)

> [!IMPORTANT]
> Once a company's status becomes "Declined", "Rejected" or "Closed", its schedules disappear from the calendar page and from reminders, and remain only on that company's own "Schedule" tab.

A few points about reminders that relate to the detail page:

- Reminders pop up only while a page of this app is open in your browser; the app checks once a minute for schedules within 14 days from today that are not yet done.
- The reminder text depends on the timing: "company name "title" starts in 30 min" (within 90 minutes), "company name "title" starts at 10:00" (earlier than that), "company name "title" has started".
- "All day" and "Deadline" schedules have no time of day, so the reminder time is calculated from 0:00 on that day. For example, with "1 h before", the reminder comes after 23:00 the day before; with "1 days before", after 0:00 the day before. Their reminder text is always "company name "title" is today" and "company name "title" is due today". Even if the reminder pops up a day or several days early, the text still says "today", so go by the schedule's own date.
- The same schedule is reminded only once in the same browser. If you later change its start time or reminder setting, it is reminded once more.
- Schedules set to "No reminder" or marked as done are not reminded.

#### Relation to calendar sync

If you have connected Google Calendar or Apple Calendar (iCloud) in Settings: see [Chapter 12 Calendar and reminders](#12-calendar-and-reminders)

- With "Live sync" turned on, schedules you add, change or delete here are synced to your calendar app automatically within a few seconds. Without it, they wait for the next scheduled sync or a manual sync.
- The title shown in the calendar app is "company name · schedule title" (the company name is not added again if the title already contains it). The location, notes, link and reminder time are synced as well.
- Sync works both ways: if you change or delete the schedule in the calendar app, it changes here too after the next sync.
- A schedule created in the calendar app whose title contains the name of one of your companies is imported as that company's schedule during sync and appears on its "Schedule" tab.

### 9-7. Images / Videos tab

This tab stores files related to the company: screenshots of the offer page, images of recruiting materials, recordings of info sessions, recordings of casual talks, and so on. Files are stored only on your own computer (`backend/data/images/`).

![The Images / Videos tab](images/guide/ch09-images-tab.png)

#### What you can upload

| Kind | Supported formats | Maximum size per file |
|---|---|---|
| Images | PNG, JPEG, GIF, WebP, BMP | 20 MB |
| Videos | MP4, WebM, MOV, MKV | 4 GB |
| Audio | MP3, M4A, WAV, OGG, WebM | 4 GB |

There is no limit on the number of files per upload. The size and format are checked by the app during the upload; a file that doesn't meet them is not saved, and a red message appears in the bottom-right corner:

- Unsupported format (for example SVG images, AVI videos, FLAC audio): "Only PNG / JPEG / GIF / WebP / BMP images, MP4 / WebM / MOV / MKV videos and MP3 / M4A / WAV / OGG / WebM audio are supported".
- Image too large: "Images must be 20 MB or smaller".
- Video or audio too large: "Videos and audio files must be 4 GB or smaller".
- Empty file: "The image file is empty".
- The app isn't running or the connection dropped: "Upload failed: the backend cannot be reached".

Among the files you drag in or select, those that are neither images nor videos nor audio (such as PDF or Word files) are simply ignored, with no message.

![The message for an unsupported format](images/guide/ch09-images-type-error.png)

#### Four ways to upload files

1. Choose files with a button: click **+ Upload** in the top-right corner of the card, or **+ Upload** to the right of a group title, and choose files in the window that opens. You can select several at once.

   ![The two "+ Upload" buttons](images/guide/ch09-images-upload-buttons.png)

2. Click the empty area: when a group has no files yet, it shows a dashed box "Click to upload, or drop images or videos here"; clicking it also opens the file chooser.

   ![The empty area when there are no files yet](images/guide/ch09-images-empty.png)

3. Drag and drop: drag files from a folder on your computer straight onto a group (the group's border turns blue) and release to upload them to that group. Dropping them elsewhere on the card uploads them to the currently selected group.

   ![Dragging files onto a group](images/guide/ch09-images-drag.png)

4. Paste a screenshot: after taking a screenshot, press Ctrl + V on this tab and the image on the clipboard is uploaded directly to the currently selected group. This doesn't trigger while the cursor is in an input field.

During the upload:

- A progress bar appears in the group receiving the files, showing "Uploading 1/3", the file name, "12.5 MB / 80.0 MB · 15%" and the overall percentage.
- After a file has been transferred, "Processing…" appears briefly.
- The button in the top-right corner of the card changes to "Uploading… 40%" and all upload buttons are disabled for the moment; dragging or pasting does nothing either, and you have to wait for this batch to finish before starting the next.
- Multiple files are uploaded one after another. When all are done, "Uploaded 3 file(s)" appears in the bottom-right corner.
- If one file fails partway (for example, it exceeds the size limit), an error message appears; the files after it are not uploaded, and those already transferred are kept.

![The progress display during an upload](images/guide/ch09-images-uploading.png)

![Upload complete](images/guide/ch09-images-uploaded.png)

#### Groups

When you have many files, you can organize them into groups, such as "Info session materials" or "Interview notes".

- If you haven't created any groups, all files are in "Ungrouped".
- Once you have groups, "Ungrouped" is shown only while it still contains files, and it comes first; other groups are listed in the order they were created.
- The number of files is shown to the right of each group title.
- Click a group and a blue vertical line appears on its left, marking it as the "currently selected group". **+ Upload** in the top-right corner of the card, pasted screenshots, and files dropped outside any group all go to this group. If you haven't selected one, they go to "Ungrouped".

![The currently selected group has a blue vertical line on its left](images/guide/ch09-images-group-selected.png)

To create a group:

1. Click **+ New group** in the top-right corner of the card.
2. Enter the group name in the input that appears (placeholder text "Group name, e.g. Interview notes", up to 100 characters).

   ![The input that appears when creating a group](images/guide/ch09-images-new-group.png)

3. Click **OK** or press Enter. Click **Cancel** or press Esc to give up. "OK" is grayed out until you enter a name.
4. The new group appears at the end of the list and automatically becomes the currently selected group.

To rename a group:

1. Click ✎ to the right of the group title (hovering shows "Rename").
2. The title turns into an input; change the name (up to 100 characters).

   ![Renaming a group](images/guide/ch09-images-rename-group.png)

3. Press Enter or click outside the input to save; press Esc to cancel. An empty name is not saved.

To delete a group:

1. Click ✕ to the right of the group title (hovering shows "Delete group").
2. A confirmation box titled "Delete group" appears: "Delete the group "name"? Its images are kept and moved to "Ungrouped"."

   ![The confirmation box for deleting a group](images/guide/ch09-images-delete-group-confirm.png)

3. Click **Delete**. "Group deleted" appears in the bottom-right corner.

"Ungrouped" can be neither renamed nor deleted.

There are two ways to move a file to another group:

- Press and hold a thumbnail, drag it onto the target group and release.
- Open the file and choose the target group in the "Group" dropdown in the viewer (choose "Ungrouped" to take it out of a group). This dropdown appears only once you have created groups.

#### Thumbnails

- Images are shown as thumbnails.
- Videos show a frame with a ▶ mark in the middle.
- Audio shows ♪ and the file name.
- Hovering shows the file name, and ✕ (delete) appears in the top-right corner.
- Videos and audio have a blue **✦ AI analysis** button in the bottom-left corner; those already analyzed show "✦ Analyzed" instead.

![The four kinds of thumbnails](images/guide/ch09-images-thumbs.png)

#### Viewing images

1. Click an image thumbnail and the image is shown enlarged over the whole window.

   ![Viewing an enlarged image](images/guide/ch09-images-viewer.png)

2. The bar at the bottom has:
   - The file name (with ↗ at the end): click it to open the original image in a new browser tab, where you can save it to your computer with the browser's own features.
   - The "Group" dropdown: moves the image to another group (only when you have groups).
3. Click anywhere on the image or the black area around it, or press Esc, to close.

#### Playing videos and audio

1. Click a video or audio thumbnail to open a large dialog titled with the file name.

   ![The dialog for playing a video](images/guide/ch09-media-viewer.png)

2. On the left is the player, with the browser's own controls (play, pause, seek bar, volume; videos can also go full screen).
3. Below the player are:
   - "↗ file name": opens the original file in a new tab.
   - The "Group" dropdown: moves it to another group (only when you have groups).
4. On the right is this file's AI analysis (see the next section).
5. Click ✕ in the top-right corner, press Esc or click outside the dialog to close it.

#### Deleting files

1. Move the mouse over a thumbnail and ✕ appears in the top-right corner.
2. Click ✕ and a confirmation box titled "Delete" appears: "Delete this file? The AI analysis of a video is deleted with it."

   ![The confirmation box for deleting a file](images/guide/ch09-images-delete-confirm.png)

3. Click **Delete**. "Deleted" appears in the bottom-right corner.

A deleted file is removed from your computer and cannot be restored. If the video is being analyzed, the analysis stops.

#### AI analysis of videos and audio

You can have the AI "watch" an info session recording or a casual talk recording: the speech is first transcribed on your computer, and the transcript is then handed to the AI to summarize.

You need to configure an AI model first. See [6-6 AI model](#6-6-ai-model)

To start an analysis:

1. Click **✦ AI analysis** on the thumbnail (this opens the dialog and starts right away), or open the video first and click **✦ AI analysis** on the right.
2. Before it starts, the right side shows a note: "The speech is first transcribed on this computer (model small, downloaded automatically on first use), then the AI chosen in Settings works out what it is about. Only the transcript is sent to the AI; the video never leaves this computer."

   ![The note on the right before an analysis starts](images/guide/ch09-media-intro.png)

3. After you click, "Analysis started; transcribing may take a few minutes" appears in the bottom-right corner. The right side shows the current stage and a progress bar:

   | Text shown | Meaning |
   |---|---|
   | Queued, waiting for another video to finish transcribing… | Only one video is transcribed at a time; the others wait in line. |
   | Downloading the speech recognition model small… | Downloading the speech model on first use (with a percentage). |
   | Loading the speech recognition model… | Loading the model into memory. |
   | Transcribing the speech… | Turning the audio into text (with a percentage). |
   | The AI is reading the transcript… | The transcript has been sent to the AI; waiting for the result. |

   ![The progress display during an analysis](images/guide/ch09-media-running.png)

4. The analysis runs in the background. You can close the dialog, do something else, and open the video later to see the result. Whether or not the dialog is still open, "✦ Analyzed" appears on the thumbnail automatically when the analysis finishes; you do not need to refresh the page.

To stop partway, click **Stop** next to the progress; "Stopped" appears. A queued analysis is cancelled right away (in about half a second); during transcription it stops after the current short segment is done; while the model is downloading, it waits for the download to finish before stopping. If it has already reached "The AI is reading the transcript…", clicking "Stop" shows "The AI is already analyzing and cannot be interrupted: the run stops when it answers, and that answer is not saved"; the analysis stops after the AI answers, the result is not saved, and nothing is added to the to-dos.

> [!NOTE]
> - The speech model is always small (about 480 MB); there is currently no place in Settings to change it. It is downloaded only once, on first use, and stored in `backend/data/whisper/`. The download requires access to huggingface.co.
> - Transcription runs on your computer, by default on the CPU, and uses all cores. A long video can take from a few minutes to several tens of minutes, and your computer will be slower meanwhile.
> - On a Windows PC with an NVIDIA graphics card, transcription can run on the card instead, which is much faster (about 5 times or more): run `.venv\Scripts\python.exe -m pip install nvidia-cublas-cu12 "nvidia-cudnn-cu12==9.*"` once in the project folder (about 1 GB), then restart offerManager. From then on the graphics card is used automatically; if it cannot be used, the CPU is used as before.
> - Only the transcript is sent to the AI. If the transcript is very long (roughly more than three hours of speech), only the first part is handed to the AI.

Viewing the result: at the top of the right side are two toggle buttons, **Analysis** and **Transcript** (the number next to "Transcript" is the number of sentences), and to their right **↻ Analyze again** and **Transcribe again**.

![The AI analysis result of a video](images/guide/ch09-media-result.png)

What "Analysis" contains:

| Part | Contents |
|---|---|
| Type and summary | A small tag says what kind of video this is (such as 会社説明会 or 社員インタビュー), followed by a few sentences of overall summary. |
| What you need to do | Things the video explicitly asks you to do yourself (such as "email us separately if you want to enter the selection"), up to 6; this part is not shown if there are none. Each has a title, a deadline (only if the video mentions one) and details. These items are added automatically to the to-dos on this company's "AI analysis" tab, and "✓ Added to to-dos" is shown under them; items that require contacting the company and whose to-do is not yet confirmed also have an **✦ AI mail** button. See [10-3 AI analysis](#10-3-ai-analysis) |
| Key points | Listed in the order they come up, up to 12, each preceded by the time it appears in the video. |
| Worth noting | Things to watch out for, up to 6. |
| Questions to ask | Questions you can ask this company in an interview or casual talk, up to 6. |
| Bottom line | "Transcribed by small · analyzed by model name · time", recording the speech model, AI model and analysis time used this time. |

What "Transcript" contains:

- At the top, "Language: ja" (the detected language) and "Length 12:34".
- **Copy transcript**: copies the full text with times to the clipboard; "Transcript copied" appears.
- Below, the text is listed sentence by sentence, each preceded by its time.

![The transcript of a video](images/guide/ch09-media-transcript.png)

> [!TIP]
> All blue times in "Analysis" and "Transcript" are clickable (hovering shows "Click a time to jump to that part of the video"); clicking one makes the player on the left jump to that point and start playing.

Analyzing again:

- **↻ Analyze again**: keeps the existing transcript and only has the AI analyze it again, which is quicker. Use it after changing the AI model or the AI output language.
- **Transcribe again**: transcribes the speech again from scratch and then analyzes it; it takes as long as the first time.

When the analysis fails, the right side shows "Analysis failed: " in red followed by the reason:

| Reason | What to do |
|---|---|
| This video has no sound to transcribe | The file has no audio track and cannot be analyzed. |
| No speech was recognized in this video | There is no recognizable speech in the file. Clicking **✦ AI analysis** again redoes everything starting from transcription. |
| Could not read this video: … | The file may be damaged or use an unusual encoding; convert it to another format (such as MP4) and upload it again. |
| The speech recognition model could not be downloaded (huggingface.co must be reachable): … | Check that your network can open huggingface.co, then click "✦ AI analysis" again. |
| Others (such as the AI not being configured yet) | Follow the message and try again. |

If the speech has already been transcribed and only the AI step failed, the message adds "The transcript is saved, so you can analyze again right away". In that case just click **↻ Analyze again**; there is no need to transcribe again.

![AI analysis failed, but the transcript is saved](images/guide/ch09-media-failed.png)

### 9-8. Notes tab

The Notes tab is one large text box for free-form notes: your thoughts on this company, interview preparation, things still to confirm, and so on (the placeholder text in the box is "Thoughts on this company, interview prep, things to confirm…").

![The Notes tab before any notes are written](images/guide/ch09-notes-empty.png)

1. Click **Notes** in the tab navigation.
2. Type in the text box. As soon as it differs from the saved content, "Unsaved" appears in the top-right corner of the card.

   ![With changes not yet saved](images/guide/ch09-notes-unsaved.png)

3. Click **Save** in the bottom-right corner, or press Ctrl + Enter (the hint "Ctrl + Enter to save" is shown in the bottom-left corner).
4. "Notes saved" appears in the bottom-right corner and "Unsaved" disappears.

   ![After saving the notes](images/guide/ch09-notes-saved.png)

Other buttons and behavior:

- **Revert changes**: discards the unsaved changes and restores the text box to the last saved content. When there are no changes, this button and "Save" are both grayed out.
- Once you have saved some content, a small blue dot appears next to the "Notes" tab name to show that this company has notes. If you clear the notes and save, the dot disappears.
- Searching in the search box of the offer list also finds text in notes. See [Chapter 8 Offer list](#8-offer-list)

> [!WARNING]
> Notes are not saved automatically. If you switch to another tab of the same company halfway through, your text is still there ("Unsaved" is still shown when you come back); but if you leave this detail page (go to another page or open another company) or refresh the browser, unsaved text is lost, without any warning. Remember to save when you are done.

### 9-9. Accepting or declining an offer on the job site

For offers synced from OfferBox / TechOffer, you can answer right from the detail page without opening the site yourself. The app uses Chrome to do it on the site for you.

> [!NOTE]
> You don't have to save the site's account and password in Settings. If you have saved them, Chrome runs in the background without opening a window and logs in automatically when needed; if not, a Chrome window opens, and if you aren't logged in there yet, log in by hand in that window, after which the app finishes the rest automatically. See [7-1 Syncing from a job site (OfferBox / TechOffer)](#7-1-syncing-from-a-job-site-offerbox--techoffer)

#### When the reply card appears

A card appears between the status bar and the tab navigation when:

- the offer was synced from OfferBox or TechOffer (offers added by hand don't have this card), and
- the site is still waiting for your answer: on OfferBox the status is "承認待ち", "再オファー" or "保留"; on TechOffer it is "未回答" or "保留"; or
- the offer is already approved on OfferBox ("承認済み"). The card is then for withdrawing; see "Withdrawing from an approved offer" below. TechOffer has no such function.

The card says "This offer is waiting for your answer on OfferBox", and if a reply deadline is set, it also shows "Reply by 2026-12-18 (5 days left)". On the right are two buttons: **Decline** and a blue **Approve**.

![The reply card shown while an answer is awaited](images/guide/ch09-site-card-waiting.png)

> [!NOTE]
> Whether the card appears depends on the site status read during the last sync. If you have already handled it on the site yourself, or the offer has expired, sync once and the card disappears. See [7-1 Syncing from a job site (OfferBox / TechOffer)](#7-1-syncing-from-a-job-site-offerbox--techoffer)

#### Approving an OfferBox offer

1. Click **Approve** on the card.
2. A confirmation box titled "Approve offer" appears: "The offer of “company name” will be approved on OfferBox. OfferBox sends a fixed thank-you line in Japanese (“Thank you for the offer, I look forward to working with you”) for you, and it cannot be undone. Continue?"

   ![The confirmation box for approving an OfferBox offer](images/guide/ch09-site-approve-offerbox.png)

3. Click **Approve** to confirm, or **Cancel**.

#### Accepting a TechOffer offer

1. Click **Accept** on the card. The "Accept · company name" dialog opens.
2. Under "Your answer to this offer", choose one option (required; the first is selected by default):
   - "I would like to go on to the selection"
   - "I would like to hear more first"
3. If you like, fill in "Message to the company (optional)", up to 2000 characters. It can be left empty (placeholder text: "May be left empty: the company is only told you are interested in the offer"). The message is sent to the company as-is, so writing it in Japanese is recommended.

   ![The dialog for accepting a TechOffer offer](images/guide/ch09-site-approve-techoffer.png)

4. Click **Accept**.
5. One more confirmation box, "Confirm: Accept", appears: "The offer of “company name” will be answered on TechOffer (Accept); this cannot be undone. Continue?" Click **Accept** to confirm.

   ![The final confirmation for accepting a TechOffer offer](images/guide/ch09-site-approve-techoffer-confirm.png)

#### Declining an offer

1. Click **Decline** on the card. The "Decline · company name" dialog opens.
2. Choose a decline reason (required). The options match the site's form; the UI shows translated text, but the original Japanese is what is sent to the site:
   - OfferBox: only one "Reason" can be chosen. The options are: Not an industry I am aiming for, Not a job type I am aiming for, Not a work location I want, Company size or listing status does not match what I want, Not drawn to the company philosophy or culture, The conditions do not match what I want (pay, days off, working hours), I do not see why I got this offer, Not enough information about the company or the work, I am or was in their selection already, e.g. through another site, The proposed dates do not work for me, I plan to end my job search, Other.
   - TechOffer: under "Reasons (choose any)" you can choose several of the nine. For each one you tick, except "Other", its detailed reasons expand below and you must choose from them as well: those marked "Choose one detail" allow only one, and those marked "Choose the details (any)" allow several.

     | Decline reason | Detailed reasons | How details are chosen |
     |---|---|---|
     | Not an industry I want | I have narrowed down the industries I want, The industries I want have changed, Not an industry I want, It is an industry I do not know, Other (free text) | Choose one |
     | Not a job type I want | I have narrowed down the job types I want, The job types I want have changed, Not a job type I want, I would like my placement decided after joining, by my aptitude, Other (free text) | Choose one |
     | The company size does not fit | I have narrowed down what I want, What I want has changed, Not the company size I want, Other (free text) | Choose one |
     | Does not match how I choose companies | How I choose companies has changed, The benefits are not good enough, I want to work in my home region, Other (free text) | Any number |
     | The keywords do not match | I am not confident in that keyword, Low relevance, Not a keyword I mean to use after joining, The keyword was unrelated, Other (free text) | Choose one |
     | I felt it is not for me | Does not match my research field, The business does not suit me, The workplace does not suit me, The locations do not suit me, The atmosphere does not seem to suit me, Other (free text) | Any number |
     | The offer does not fit my current job-search stage | My job search is already over, Too busy with my studies (research, thesis), I have already narrowed down the companies I apply to, I am in (or will enter) the selection of a competitor, Other (free text) | Any number |
     | I am or was in their selection already | Already in their selection through another route, still going on, Already went through their selection through another route, finished | Choose one |
     | Other | No detailed reasons | None |

   ![The dialog for declining an OfferBox offer](images/guide/ch09-site-decline-offerbox.png)

   ![The dialog for declining a TechOffer offer](images/guide/ch09-site-decline-techoffer.png)

3. Fill in "Details (optional, sent to the company)", up to 2000 characters.
   - OfferBox: this text box is always shown.
   - TechOffer: it appears only when you chose "Other", or chose "Other (free text)" among the detailed reasons.
   - The content is sent to the company, so Japanese is recommended. The placeholder text in the box is "e.g. (sent to the company, best in Japanese): 志望する業界と異なるため、今回は辞退させていただきます。"
4. Click the red **Decline** in the bottom-right corner. This button stays grayed out until the reasons (and any required detailed reasons) are all chosen.
5. A confirmation box, "Confirm decline", appears: "The offer of “company name” will be declined on OfferBox, and it cannot be brought back. Continue?" Click **Decline** to confirm.

   ![The final confirmation before declining](images/guide/ch09-site-decline-confirm.png)

> [!CAUTION]
> Both approving and declining really submit your answer on the job site. The company will see it, and it cannot be undone after submitting. Check the company name once more before the final confirmation.

#### Withdrawing from an approved offer (OfferBox only)

If you approved an offer on OfferBox and then decide against it, you can cancel the approval, the same as "オファー承認の取り消し" on the site. The card says "You approved this offer on OfferBox" and has only a red **Withdraw** on the right.

1. Click **Withdraw**. The "Withdraw from an approved offer · company name" dialog opens.
2. Write the "Message to the company" (required, up to 2000 characters). Click **Write with AI** to have it drafted from your conversation with the company. The row above holds topics (such as "Accepted an offer from another company" or "Too busy with studies to go on"): choose one and the AI gives it as the reason; click it again to clear it. **＋ Custom** adds a topic of your own, which then works for every company; its **×** deletes it. The box beside the button takes further points you want to make. You can edit the draft, or click **Undo** to get the earlier text back. It is sent to the company as is, so Japanese is best.
3. Answer "Did you get to talk with the company directly after approving?" (required). With "Yes", also choose at least one kind of contact.
4. Choose the "Reason" (required, not shown to the company). "I felt it is not for me" appears only when the previous answer is "Yes", and needs at least one detail. "Other (free text)" needs its text filled in.
5. Click **Withdraw**, then **Withdraw** again in the "Confirm withdrawal" box.

On success the status becomes "Declined" automatically (an offer already in an ended status stays as it is), and "Accepted offer withdrawn on OfferBox (reason)" is added to the progress log, with the message to the company in its note.

> [!CAUTION]
> A withdrawn offer cannot be brought back; do not withdraw while a selection is under way. Open かんたん日程調整 (easy scheduling) invitations of this company are declined too.

#### What happens after you submit

1. "Submitted; Chrome is doing it in the background…" appears in the bottom-right corner and the dialog closes.
2. The two buttons on the card disappear and the progress is shown instead (using "Approve" as an example):
   - "Approve: waiting"
   - "Approve: in progress on OfferBox…"
   - When declining, "Reason: …" is also shown next to it.

   ![After submitting, the card shows the progress](images/guide/ch09-site-card-running.png)

3. The page refreshes the progress automatically every 3 seconds, so you don't need to refresh it yourself. You can stay on this page or go do something else.
4. If the site happens to be syncing, the action stays at "waiting" and starts automatically after the sync ends (it checks about every 15 seconds). Conversely, while the action is running, a sync of this site cannot start.
5. On success:
   - If you still have this page open, "Approve: done" or "Decline: done" appears in the bottom-right corner.
   - The card title changes to "Answer on OfferBox", with a green "Approve: done 2026-12-10 15:30" below it. This result stays for 24 hours, after which the card disappears.
   - Approval succeeded: if the status was "Reviewing", it becomes "In selection" automatically (other statuses stay as they are).
   - Decline succeeded: the status becomes "Declined" automatically; if it was already in an ended status at the time (for example "Rejected" or "Closed"), it stays as it is.
   - "Offer accepted on OfferBox" or "Offer declined on OfferBox (reason)" is added to the progress log, plus a "Status: … → …" entry if the status changed.

   ![The reply card after a successful approval](images/guide/ch09-site-card-done.png)

6. On failure:
   - If you still have this page open, a red "Failed: reason" appears in the bottom-right corner.
   - The card shows a red "Approve: failed" with the specific reason, and the "Decline" and "Approve" buttons reappear so you can try again.

   ![The reply card when processing failed](images/guide/ch09-site-card-failed.png)

Failure reasons and what to do:

| Reason shown | Meaning and what to do |
|---|---|
| On OfferBox this offer no longer waits for an answer (expired or already answered), so nothing was done. Sync to check its status | The offer can no longer be answered on the site. Sync once so the local status catches up. |
| The OfferBox page did not look as expected and its buttons were not found, so nothing was submitted. A screenshot is saved in the data folder | The site has changed or the page didn't load; nothing was submitted. You can try again later; the screenshot is saved under `backend/data/` (`offerbox_action_failed.png` or `techoffer_action_failed.png`). |
| OfferBox did not take the withdrawal; the offer is still approved there. Check what you entered, or do it on the site | When withdrawing from an approved offer, the site did not accept the form; the offer is unchanged. Correct what you entered and try again, or cancel it on the site. |
| OfferBox refused it (…) | The site did not accept this submission. Check the situation on the site. |
| Could not confirm that OfferBox took it; it may have gone through. Check on the site | It was submitted but no result was seen. **Don't retry right away**; first check on the site whether it went through, then sync once. |
| Auto login to OfferBox did not work. Check the account in the settings | The account or password saved in Settings is wrong. Correct it in Settings and try again. |
| Login not completed (window closed or timed out) | No account and password were saved, and the Chrome window that opened was closed without logging in, or you waited too long. Try again and log in in the window. |

Messages that appear immediately when you click a button:

| Message | Meaning |
|---|---|
| This offer is not waiting for an answer, so it cannot be approved / declined. Sync to check | The site status recorded locally is no longer waiting for an answer. |
| This offer is already being answered; wait for it to finish | The previous approval / decline hasn't finished yet. |

> [!IMPORTANT]
> To avoid submitting twice, failed actions are not retried automatically. The detailed run log is written to `backend/data/offerbox_action.log` or `backend/data/techoffer_action.log`.

---

## 10. AI features

All AI features in Offer Tracker are used from the offer detail page. There are four kinds:

| Feature | Where | What it does |
|---|---|---|
| Company research | The "Company research" tab on the offer detail page, or the "Research" button on each row of the Offer list | Searches the web for the company, compiles pay, housing, overtime, reputation and other information, and gives a score from 0 to 100 |
| AI analysis | The "AI analysis" tab on the offer detail page | Reads the company's site messages and mail together and lists the to-dos you have not done yet, the dates to put on your calendar, and the things you are waiting on the company for |
| Messages | The "Messages" tab on the offer detail page | Shows the site messages synced from OfferBox / TechOffer; each message shows a one-line AI summary |
| Video and audio analysis | The "Images / Videos" tab on the offer detail page | Transcribes recordings such as info session videos on your computer, then has the AI summarize the key points |

There are also two automatic processing switches that let AI analysis and company research run in the background.

![The AI features are spread over these four tabs of the offer detail page](images/guide/ch10-detail-tabs.png)

> [!IMPORTANT]
> What the AI produces only helps you organize information. It can misread, miss things or be out of date. For important information such as pay, deadlines and interview times, always go by the original text the company sent and its official documents.

### 10-1. Before you start

#### Set up the AI first

Every AI feature requires you to pick an AI and finish setting it up under "AI model" on the "Settings" page first. See [6-6 AI model](#6-6-ai-model). Two AIs are currently available: DeepSeek (enter an API key) and ChatGPT (sign in with your account).

Until the AI is set up:

- The **Start research** button on the "Company research" tab is gray and cannot be clicked, and the card shows a one-line hint:
  - With DeepSeek selected: "DeepSeek API key is not set. Enter it on the Settings page, or set the environment variable `DEEPSEEK_API_KEY`."
  - With ChatGPT selected: "Not signed in to ChatGPT. Sign in or enter an API key on the Settings page, or pick another AI."
  - The word "Settings" in the hint is a link that takes you straight to the Settings page.
  - If this company already has a research report from before, the report is still shown below this hint and you can read it; you just cannot run the research again until the AI is set up.

  ![Without an AI set up, the "Start research" button cannot be clicked](images/guide/ch10-research-not-configured.png)

- The "AI analysis" button can be clicked, but a red error message pops up at the bottom right (for example "DeepSeek API key is not set. Enter it on the Settings page, or set the DEEPSEEK_API_KEY environment variable.") and nothing is produced.

  ![Clicking "Analyze" without an AI set up shows an error message](images/guide/ch10-analysis-not-configured.png)

- The video and audio analysis button can also be clicked: speech-to-text runs on your computer as usual, and only the step that hands the text to the AI fails. The player window shows in red "Analysis failed: (reason) · The transcript is saved, so you can analyze again right away". The transcript is kept; once the AI is set up, click **↻ Analyze again**.

#### Cost and time

The AI features call the AI you chose in Settings, and the cost follows that AI's own rules (pay-as-you-go plans deduct from your balance; account sign-ins use up your account's quota). See [6-6 AI model](#6-6-ai-model) for details. The app itself does not calculate or show any amounts. Roughly how much each feature uses and how long it takes:

| Feature | What one run does | Approximate time |
|---|---|---|
| Company research | 14–18 web searches; reads up to 44 web pages (up to 14 from the official site and up to 30 from other sites), with one AI call per page; then one more AI call to write the report. If any of the four items monthly pay, allowances, bonus or housing is missing, it adds 2–11 more searches, reads up to 12 more pages (again one AI call per page), and makes one more AI call to fill the gaps | A few minutes |
| AI analysis | Only one AI call per company per run; no call when there are no new messages or mail | Tens of seconds |
| Video and audio analysis | Speech-to-text runs on your own computer and costs nothing; then one AI call summarizes the transcript | Transcription can take several minutes; longer videos take longer |

> [!NOTE]
> Company research is the feature that uses the most. With ChatGPT, every web search is itself an AI call and also uses up your account quota. Try it manually on one or two companies first, check the results and the cost, and only then consider turning on "Auto company research".

#### Output language

Text the AI writes (research reports, to-dos, schedule notes, video summaries and so on) uses the "AI output language" under "Settings" → "General", regardless of the interface language. See [6-2 General](#6-2-general) for how to change it.

- After you change the AI output language, results that already exist are not translated automatically and stay in their original language.
- Company research: click **Re-run research** and the new report is in the new language.
- AI analysis: click **Redo all** and the results are rewritten in the new language. If the company happens to have new messages or mail, when you click "Analyze new" (or auto analysis runs), the app notices the saved analysis is in a different language and also rereads all messages and mail automatically.
- Video analysis: open the video and click **↻ Analyze again**. It reuses the existing transcript and only has the AI summarize again in the new language.
- Proper nouns such as the company's official name and names of programs are kept in the original Japanese.

### 10-2. Company research

Company research searches the web for the company's official site, job sites and review sites, then has the AI compile a report in a fixed format and give a score. Every numbered piece of information in the report can be clicked to open the original web page.

> [!NOTE]
> Reports are saved by company name: multiple offers from the same company (exactly the same company name) share one report. If you research, re-run or clear it from any of those offers, all the others see the same report.

#### Start research

1. Open an offer's detail page and click the **Company research** tab.
2. When there is no report yet, the card shows: "No research report yet. Click "Start research" to search the company website, job sites and review sites, then (AI name) summarizes pay, housing, overtime and other employment details and gives scores."

   ![The "Company research" tab before there is a report](images/guide/ch10-research-empty.png)

3. Click **Start research** at the top right of the card. The button immediately turns into a gray "Investigating…" and the research starts running in the background.
4. Wait a few minutes. When it finishes, "Research complete" appears at the bottom right and the report shows up automatically.

   ![The report appears automatically when research is complete](images/guide/ch10-research-done.png)

While the research runs, you can switch to other tabs or other pages, or even close the browser page; the research keeps going (as long as the app itself has not exited). When you come back to this tab, it shows the current progress.

> [!TIP]
> Research takes into account the education level you chose under "Settings" → "General": if it is Master or Doctorate, there is one extra search for starting pay at that level, and only the pay tier for your level is used when reading pay. So check that your education setting is correct first; see [6-2 General](#6-2-general).

#### What you see while research runs

While research runs, a progress area appears at the top of the card:

- On the left are the current stage and progress, for example "Extracting facts from pages 12/30". The stages, in order:

  | Stage | What it is doing |
  |---|---|
  | Preparing | Just started |
  | Searching the web | Searches the web for the company with a fixed set of Japanese keywords (company overview, new-grad starting pay and bonus, housing allowance and company housing, overtime and leave, turnover rate, promotion, reviews, whether it is a dispatch company, etc.); once the official site is found, searches 3 more times within it |
  | Crawling the official site | Once the official site is found, reads its company overview, recruiting, benefits and similar pages (up to 24 pages, at most 6 of them about products and business), including a separate recruiting subdomain such as recruit. or the company's own recruiting site on another domain; recruiting pages elsewhere that the site links to are noted and read first in the next stage. Skipped if the official site could not be determined |
  | Fetching pages | Reads the job site, review site and other pages found by search (keeps up to 30 pages; pages that do not mention this company are dropped) |
  | Extracting facts from pages | The AI goes through the pages one by one and extracts facts about this company |
  | Writing the report | The AI combines all the facts into a report; this step usually takes the longest |
  | Following up missing items (official site first, then other sites: extra search + AI) | Appears only when monthly pay, allowances, bonus, housing, hours and leave, turnover and tenure, or the review rating could not be found: the missing items are searched for on the official site first, then on other sites, and the AI is asked once more. If a score item still has no figure at all after that, the AI writes more specific searches from clues such as the representative, location and business, and one more round follows |

- On the right are the percentage, "3:05 elapsed" and "about 1:20 left" (minutes:seconds). The estimate is based on the average time of previous successful research runs (a set of defaults is used when there are none yet) and is only a guide. The progress bar only moves forward, never back.
- Below the progress bar is "AI conversation", with a counter such as "5/31 done" next to it (it appears only after the AI starts reading pages). It shows in real time everything sent to the AI, the AI's reasoning and its answers, and scrolls automatically to the latest content. The four buttons above it, "All", "Report", "Page extraction" and "Failed", filter it. You can only watch here; you cannot ask the AI follow-up questions. If it makes no sense to you, you can ignore it; it just lets you see what the AI is doing (see "AI log" below for what each part means).

![The progress area while research runs](images/guide/ch10-research-progress.png)

While research runs:

- The button at the top right shows "Investigating…" and cannot be clicked; **Clear research** cannot be clicked either.
- If the company already had a report, the old report stays visible below the progress area until the new one replaces it.
- Once research has started there is no "stop" button; you can only wait for it to finish (successfully or not).

#### Reading the report: score and summary

At the very top of the report is **What this company does**: one or two plain sentences on what the company does and who it sells to. Reports made before this was added show the first sentence of "Main business" instead; run the research again to get the new text.

Below it are a colored score box and a summary.

![Top of the report: score box and summary](images/guide/ch10-report-score.png)

- **Score box**: the large number is the total score and the letter below it is the grade.
  - When no "Most wanted company" is set: the large number is the raw total from 0 to 100, with the grade (S / A / B / C / D) below.
  - When a "Most wanted company" is set and that company already has a total: the large number is the scaled relative score, and below it is "grade · raw score", for example "A · 82". Hovering over the box shows "Scaled so that (company name) ((its score)) = 100; raw score (raw score)".
  - "—" means no total could be calculated for this report (see "Total score and grade" below).
  - The box color follows the raw total in four bands: 80 and above, 65 and above, 50 and above, and below 50. It is gray when there is no total.
- **Company name**: the official company name (in Japanese) as confirmed by the AI. Next to it you may see:
  - A dispatch judgment tag: "⚠ Dispatch / SES", "Not dispatch" or "Dispatch: undetermined", followed by the business type: In-house business, Contract development, SES (client-site engineers), Staffing / dispatch, Mixed or Unknown. "⚠ Dispatch / SES" means the AI judged that new hires mainly work stationed at client companies, so pay special attention. When the business type is "SES (client-site engineers)" or "Staffing / dispatch", it is always tagged "⚠ Dispatch / SES".
  - "Official site ↗": opens the company's official site in a new tab (only if the official site was found).
- **Summary**: an overall conclusion in three or four sentences. If there are several companies with the same name, the AI explains here which one it judged.
- "Basis for dispatch judgment:": the AI's reasons for the dispatch judgment. If a worker dispatch business license was found, "License no. …" is also shown.
- A line of small gray text at the bottom:
  - "Confidence High / Medium / Low": the AI's own assessment of how much it knows about this company. If the model attaches an explanation after the confidence, the interface shows that raw text (for example "Confidence medium — …") instead of "High / Medium / Low".
  - "Data coverage 60% · Unscored 5%": how much of the total score's weight was calculated from objective figures, and how much was left unscored for lack of evidence.
  - "Web pages 18/32 used": how many of the pages read yielded useful information.
  - The name of the AI model that produced the report, and when it was produced.

The small number boxes in the text (such as 3 or 7) are source numbers. Clicking one opens the original web page in a new tab, and hovering shows the page title. Green numbers come from the company's official site (hovering shows "Official site · (page title)"); numbers from other sources are blue.

#### Reading the report: pay cards

Below the summary is a row of pay cards. Amounts are shown in units of 万 (10,000 yen), such as 26.5万.

![Pay cards and the number check](images/guide/ch10-report-money.png)

| Card | Large text | Small text |
|---|---|---|
| Monthly total | The new-grad monthly pay for your education level (including fixed overtime pay) | "Incl. fixed overtime pay 4.5万 (30h)", "Includes 30h fixed overtime, amount not public" or "No fixed overtime pay found". When monthly pay cannot be found, the large text shows "Unknown" and the small text shows "No site discloses the new-grad starting pay" |
| Hourly pay | The monthly total (excluding fixed overtime pay) as an amount per hour, for example "¥1,295"; "Unknown" when monthly pay cannot be found | "Excl. fixed overtime pay" when there is fixed overtime pay; "Incl. 20h fixed overtime" when only the overtime hours were found. See below the table for how it is calculated |
| Overtime hourly pay | The fixed overtime pay as an amount per hour, for example "¥1,625"; "Unknown" when the amount or the hours are not public. This card is missing when there is no fixed overtime | The reason when it shows "Unknown": "20h fixed overtime, amount not public" or "Fixed overtime pay ¥52K, hours not public" |
| Base pay + allowances | Base pay plus the allowances every new graduate gets each month as a fixed amount (excluding fixed overtime pay) | How much of it is allowances, for example "Allowances ¥30K"; "No fixed allowances" when there are none and "Allowances not found" when nothing was found |
| Bonus | How many months of pay the yearly bonus adds up to, for example "4.5 months"; "Unknown" if not found | "2 times a year" (only when the number of payments was found) |
| Estimated first-year income | Monthly total × 12 + base pay × bonus months; "Unknown" when the bonus months or base pay are unknown | None |
| Housing support | "2.0万/month" when a housing allowance amount was found; "Company housing" when only the company housing rent was found; "Not found" when neither was found | "Housing allowance", "Company housing rent 1.5万/month"; nothing without an amount |
| vs. new-grad benchmark | The ratio of this company's yearly income (excluding fixed overtime pay) to the national new-grad benchmark, for example "108%". This card is missing when the base pay cannot be found | None |

The two hourly rates are calculated separately:

- **Hourly pay** = (monthly total − fixed overtime pay) ÷ regular hours a month. Regular hours a month = (365 − annual holidays) × working hours a day ÷ 12; hover over the "Hourly pay" card to see the numbers used. Unknown annual holidays count as 120 days, and unstated daily hours as 8.
- **Overtime hourly pay** = fixed overtime pay ÷ the hours it covers. When only the hours were found and not the amount, "Hourly pay" is the monthly total ÷ (regular hours a month + fixed overtime hours).

Below the cards are a few lines of small text:

- "Pay data: …": where the monthly pay comes from. The first one found in this order is used; a small tag next to the card title and next to the pay score also shows it:
  1. the company's official site (tag "Official site");
  2. the tier for your education level in this offer's job posting (tag "Job posting"; the next lower level when yours is missing, and the line says which);
  3. a new-grad recruiting page on a site such as マイナビ (no tag);
  4. the monthly pay the company wrote in its offer title or messages, such as 「月給30万～」 (tag "Company message", for reference);
  5. the lowest monthly pay of a mid-career posting, or an early monthly pay given in a review (tags "Mid-career, reference" and "Review, reference").
  - With 4 or 5, a highlighted line above the summary says that the pay part of the score is for reference only, and the pay is not filled into the offer. When nothing is found it shows "No salary data found"; the app never makes up a figure.
  - Bonus months are taken in the same order: official site, job posting, new-grad recruiting page.
- "Benchmark: 厚生労働省 令和7年賃金構造基本統計調査 (base pay only, excluding overtime and bonus)": the source of the national new-grad average used for comparison (shown only when the base pay was found).
- If this offer has synced job postings that include monthly pay, it shows "Monthly pay in this position's posting: …" (when there are several postings, the one with the highest monthly pay is used), followed by:
  - ", the same as found on the web" (less than 3% apart);
  - "; the … found on the web differs by …. Go by what the company tells you." (3% or more apart; at 10% or more this line turns a conspicuous color);
  - "; no verifiable monthly pay was found on the web".
  - This line is only a reminder to double-check; it does not itself affect the score.
- **Number check**: the app checks every number used in the scores against the original text of its source page.
  - When everything matches: "All 12 numbers used in the scores were found in the source text."
  - When some do not match: "2 of 12 numbers could not be found in their source text, so they are not shown or scored:", followed by a list of which number it is, its original value and the reason. There are four reasons: "the number is not in the source text", "no source given", "the source is only the search AI's account, not the page itself", and "not in the official site or a new-grad posting; only mid-career postings, reviews or an estimate give it".
  - "Amounts found only in employee reviews, left out of the pay score (reviewers differ and conditions often apply):": allowance amounts that appear only on review sites are listed here and are not counted in the pay score.

> [!NOTE]
> If this area shows "This report uses an old format and has no pay cards. Click "Re-run research" to generate one.", the report was produced by an older version. Re-run the research once.

#### Reading the report: the six score items

Below the pay cards are six score items, each scored 0–10, each with a score bar and a one-line reason (hover over an item to see the full reason).

![The six score items](images/guide/ch10-report-dims.png)

- The "×25%" after the name is the item's weight in the total score.
- The small tag after the weight tells how the score was obtained:
  - "Data": calculated from objective figures with a fixed formula (hovering shows "Calculated from objective data").
  - "AI": judged by the AI against the scoring rubric (hovering shows "(AI name) judged this against the scoring rubric").
- A score shown as "—/10" means there was no evidence at all for the item; it is not scored and does not count toward the total.

| Score item | Weight | How the score is obtained |
|---|---|---|
| Salary | 25% | Always calculated from data; see "How the salary score is calculated" below |
| Work-life balance | 20% | Calculated from data when any of average monthly overtime, annual holidays, or paid leave taken (rate or days) was found; judged by the AI when none was |
| Stability | 20% | Calculated from data when any of 3-year turnover (or the share of the last 3 years' new grads who left, or annual turnover), average tenure, or employee count was found; judged by the AI when none was |
| Growth outlook | 15% | Judged by the AI: industry position, and how complete the training and promotion systems are |
| Reputation & culture | 15% | Calculated from data when an overall rating (out of 5) from a review site was found; otherwise judged by the AI |
| Foreigner-friendliness | 5% | Judged by the AI: number of foreign employees, language environment, visa support; not scored when the sources say nothing at all about foreign employees |

For items calculated from data, each number is converted to a sub-score from 0 to 10 using the table below (values between two reference points are interpolated proportionally; values beyond either end get that end's score), and the sub-scores found within the same score item are averaged. The reason lists each number and its sub-score, for example "Avg. overtime 15.9h → 9.4 · Annual holidays 127 days → 9.8".

| Number | Belongs to | Reference points (value → score) |
|---|---|---|
| Avg. overtime (h/month) | Work-life balance | 10 → 10, 20 → 9, 30 → 7, 45 → 3, 60 → 0 |
| Annual holidays (days) | Work-life balance | 100 → 0, 105 → 1, 110 → 3, 115 → 5, 120 → 7, 125 → 9.5, 128 → 10 |
| Paid leave taken (%) | Work-life balance | 20 → 1, 40 → 4, 55 → 6, 70 → 9, 85 → 10 |
| Paid leave taken (days) | Work-life balance | 5 → 2, 8 → 5, 10 → 7, 13 → 9, 16 → 10 |
| 3-year turnover (%) | Stability | 5 → 10, 10 → 9, 20 → 7, 32 → 5, 45 → 2, 60 → 0 |
| New grads of the last 3 years who left (%) | Stability | 3 → 10, 6 → 9, 12 → 7, 19 → 5, 27 → 2, 36 → 0 |
| Annual turnover (%) | Stability | 1 → 10, 3 → 9.5, 5 → 8, 10 → 5, 15 → 3, 25 → 0 |
| Average tenure (years) | Stability | 2 → 0, 5 → 4, 8 → 6, 12 → 8, 15 → 9.5, 18 → 10 |
| Employees | Stability | 10 → 1, 50 → 3, 100 → 4.5, 300 → 6.5, 500 → 7.5, 1000 → 9, 3000 → 10 |
| Review rating (/5) | Reputation & culture | 2.5 → 2, 3.0 → 5, 3.3 → 6.5, 3.5 → 7.5, 3.8 → 9, 4.0 → 9.5, 4.3 → 10 |

Additional notes:

- When both the paid leave rate and paid leave days are found, only the rate is used; when more than one of 3-year turnover, the share of the last 3 years' new grads who left, and annual turnover is found, only the first of them is used, so the same thing is not counted twice.
- The share of the last 3 years' new grads who left is worked out by the app: leavers (離職者数) ÷ new-grad hires (新卒採用者数) over the latest 3 years a page gives. It is not used for fewer than 5 hires in total. Recent hires have not been there long, so it comes out lower than 3-year turnover and has stricter reference points.
- For the review rating, the company-wide overall rating on OpenWork takes priority: if an OpenWork page was read, it is used; only otherwise is another review site's rating used. The reason states which site it came from.
- When the job posting states annual holidays or average monthly overtime (job postings synced from OfferBox), the figures in the job posting are used directly.
- When the company name is followed by a division (for example "株式会社〇〇　△△事業部"), the legal entity's name "株式会社〇〇" is searched as well. Numbers the division does not publish itself are taken from the same legal entity as a whole or its other divisions, and are scored too. The cards and scores concerned are marked "Same company, reference", and a line below the cards says which numbers they are. They are not the division's official terms, so confirm them in the interview.
- Every other number has to pass the "Number check" above; numbers that cannot be verified are not scored.

#### How the salary score is calculated

The salary score compares this company's new-grad yearly income with the national new-grad average:

1. First take the benchmark monthly pay for your education level (new-grad starting pay from the Ministry of Health, Labour and Welfare statistics, excluding overtime and bonus):

   | Education in Settings | Benchmark | Benchmark monthly pay |
   |---|---|---|
   | Bachelor | Bachelor's graduates | 262,300 yen |
   | Master | Master's graduates | 299,000 yen |
   | Doctorate | Master's graduates | 299,000 yen |

2. Calculate this company's yearly income: (base pay + fixed monthly allowances) × 12 + base pay × bonus months. Fixed overtime pay is not included; neither is housing support such as housing allowances or company housing (these usually apply to only some employees). When only the monthly total was found and not the base pay, the base pay is estimated as "monthly total − fixed overtime pay − fixed allowances".
3. Calculate the benchmark yearly income: benchmark monthly pay × (12 + 4). In other words, a typical company is assumed to pay 4 months of bonus.
4. When the bonus months cannot be found, no bonus is assumed for this company: both sides compare only 12 months of monthly pay, and the reason says "New-grad bonus months unknown: monthly pay compared only, no bonus assumed". Only the actual number of bonus months stated on the company's official site or new-grad recruiting pages is used; months that appear only in mid-career postings or reviews, or months that were estimated, are not used.
5. Divide one by the other to get the ratio. Matching the benchmark is 7 points; each 1% above adds 0.25 points and each 1% below subtracts 0.25 points. 12% or more above is the full 10 points, and 28% or more below is 0 points.

The reason gives the actual numbers, for example "Base + allowances ¥270,000/month, +3% vs the new-graduate average of ¥262,300 (excl. fixed overtime pay) · Bonus taken as 4.5 months · Estimated annual pay is 106% of the new-graduate benchmark".

About education level:

- When the company's starting pay is tiered by education level, the report uses only the tier for your level; if there is no separate tier for Doctorate, the Master tier is used.
- When the company does not tier by education level, the amount applies to every level.
- When the company gives a range (such as "月給 26万～34万"), the cards and the score use the lower bound, and the full range is written under "Monthly salary / starting pay" further down.
- If you change your education level in Settings later, existing reports do not change with it; you need to re-run the research.

#### Total score and grade

- Total score = the weighted average of the six score items by their weights, converted to 0–100 and rounded to a whole number. Items with no score are left out (the remaining items share the weight in proportion to their own weights).
- When the salary score cannot be calculated (neither base pay nor monthly pay was found), the whole report has no total: the score box shows "—" and there is no grade. This keeps a score that lacks the most important item from being taken as a complete assessment.
- Grades:

  | Total | Grade |
  |---|---|
  | 90 and above | S |
  | 80–89 | A |
  | 65–79 | B |
  | 50–64 | C |
  | 49 and below | D |

![No total when monthly pay cannot be found](images/guide/ch10-report-no-total.png)

#### Scaling with the "Most wanted company" as 100

After you enter a company under "Most wanted company" in "Settings" → "General" and save it (see [6-2 General](#6-2-general)), every company's research score is scaled against it:

- Relative score = this company's raw total × 100 ÷ the "Most wanted company"'s raw total, rounded. Companies better than it go above 100, worse ones go below 100, and it itself is 100.
- The relative score is shown in two places: the score box on the "Company research" tab, and the "Research" column of the Offer list (hovering shows "Raw score …").
- The grade (S / A / B / C / D) and the color always follow the raw total and do not change with scaling.
- While the "Most wanted company" itself has no research total yet, nothing is scaled and raw scores are still shown. When you save a company in Settings that has no total yet and the AI is already set up, the app immediately starts a research run for it automatically.
- The "Most wanted company" does not need to be an offer on your list. Its own research report opens from the **View** button on that row of the Settings page; the content and actions there are exactly the same as company research here.

![Entering the "Most wanted company" in Settings](images/guide/ch10-benchmark-setting.png)

#### Reading the report: details

Below the score items come these sections in order. Anything that could not be found is shown in gray as "Unknown" or "Not found on any site".

- **Allowances** (with "Based only on web pages found by search" next to the heading): one row for each kind of allowance that appears on the web pages, with its name (kept in the original Japanese), a tag "Fixed" (paid every month as a fixed amount to every new graduate) or "Conditional" (with conditions or paid as incurred), the monthly amount (such as "2.0万/month", only when found and verified), the payment conditions and the source numbers. When none at all was found, it shows "Not found on any site".
- **Housing support** (likewise based only on web pages): three rows, "Company housing / dorm / leased housing", "Housing allowance / rent subsidy" and "Relocation / transfers".

  ![Allowances and Housing support](images/guide/ch10-report-allowance-housing.png)

- **Salary breakdown**: Monthly salary / starting pay, Base pay + fixed overtime pay, Bonus, Pay raise, Allowances, Company average annual pay.
- **Working hours & leave**: Working hours / flextime / remote, Average monthly overtime, Annual holidays, Paid leave, Maternity / parental leave.
- **Benefits**: Retirement benefits / pension, Social insurance, Training / certification support, Other benefits.
- **Workforce**: Average age, Average tenure, Turnover rate, Hiring numbers, Foreign employees.
- **Promotion prospects**: Evaluation and promotion system, Promotion speed, Promotion chances in reviews.
- **Basic info**: Founded, Headquarters, Employees, Capital, Listing, Industry, Website.

  ![The groups of employment information](images/guide/ch10-report-employment.png)

- **Main business**, **Financials and funding**, **Employee reputation**: a paragraph of text each (not shown if the AI did not write one).
- **Strengths**, **Risks**: listed point by point.
- **Questions to ask in the interview**: questions the AI suggests you confirm with the company in a casual talk or interview.
- **Where to verify**: information that could not be found online and that you should verify yourself, and where to verify it.

  ![Text sections, strengths and risks, and suggested questions](images/guide/ch10-report-texts.png)

- **AI conversation**: collapsed by default, with "Everything sent to (AI name) for this report, its reasoning and its answers" next to the heading. Click the heading to expand it ("Loading…" appears first). Inside is every AI exchange of this research run, and below it is a **View the full AI log** button that opens the "Research AI log" window described below.
- **Sources** (with "Green marks the official company site; gray marks pages with no usable information" next to the heading): every web page read in this research run, in number order. The number box is green for the official site, blue for other useful pages, and gray for pages with no usable information. Each row has the number, the page title (click to open it in a new tab) and the page type: Official site, Graduate recruiting, Mid-career recruiting, Reviews, News, Database or Other. It may also show:
  - "same legal entity": appears only when the company name includes a division; the page is about the legal entity as a whole or another division.
  - "fetch timed out", "fetch refused: HTTP 403" or "fetch failed: …": the app could not open this page itself and only has the summary from the search results. When no page of the official site could be opened, "The official site … could not be fetched this time (…)" appears above the list; try researching again later.
  - "search summary only": this entry's content is not the original page but the search AI's account of it (only appears when researching with ChatGPT). It is less reliable, and its numbers are not used in the scores.
  - "5 facts": the number of facts extracted from this page.

  ![Sources and disclaimer](images/guide/ch10-report-sources.png)

- At the very bottom is a disclaimer reminding you that numbered information can be clicked and checked, that review figures are for reference only, and that important conditions should follow the company's official documents.

Besides web pages, the AI also refers to this offer's own materials when writing the report: the synced job postings (up to 3, excluding their pay), the site messages the company sent, the mail assigned to this company (excluding mail you sent yourself), the content of the company's videos you have already analyzed, and the position, location, work style, tags, notes and so on that you entered. When citing these materials, the report does not use a number but marks the source in the AI output language: in Chinese `（募集要项）`, `（消息）`, `（邮件）`, `（视频）`; in Japanese `（募集要項）`, `（メッセージ）`, `（メール）`, `（動画）`; in English `(posting)`, `(message)`, `(mail)`, `(video)` (reports generated earlier stay as they were). Pay and housing support, however, use only what was found on web pages.

> [!NOTE]
> Once research finds the monthly pay, if this company's offer has no "Monthly pay" filled in yet, the monthly total found is filled in automatically. A monthly pay you entered yourself is never overwritten.

#### Re-run research and Clear research

Once there is a report, the buttons at the top right of the card become **Re-run research** and a red **Clear research**.

![The buttons at the top right of the card once there is a report](images/guide/ch10-research-buttons.png)

**Re-run research**

1. Click **Re-run research**. No confirmation appears; it starts right away.
2. The process is the same as the first time. Each run searches the web again and does not reuse the previous search results.
3. On success the new report replaces the old one; on failure the old report stays as it is.

Good times to use it: the report was produced a long time ago; you changed your education level or AI output language, or switched AIs; the report shows the old-format notice; the company sent new messages or mail, or you analyzed a new company video.

**Clear research**

1. Click **Clear research**.
2. A confirmation titled "Clear research" appears: "Clear the research report of "(company name)"? Every offer of the same company shares this report; the AI records are kept."

   ![The confirmation before clearing research](images/guide/ch10-research-clear-confirm.png)

3. Click **Clear research** to confirm. "Research cleared" appears at the bottom right and the card goes back to the no-report state.

After clearing, the company's research score in the list also disappears and the "Research" button shows up in the list again. The AI log is not deleted. You cannot clear while research is running.

#### AI log

As long as this company has any research records (successful or not), an **AI log (3)** button appears at the top right of the card; the number in parentheses is the number of saved records. Click it to open the "Research AI log" window:

![The "Research AI log" window](images/guide/ch10-research-log.png)

- The drop-down at the top selects which research run to view; each option reads "start time · model · Succeeded / Failed · duration". When the window opens, the run behind the current report is selected.
- **Export JSON**: downloads the currently selected record as a file (with a name like `research-run-12.json`). Attach this file when you report a problem to someone.
- A summary line: Succeeded / Failed, the model, "took 3m05s", "31 AI calls". If the run failed, the reason is shown below in red.
- "Stage timeline": how long each stage took.
- "AI conversation": every exchange with the AI in this research run. Above it are four filter buttons: "All", "Report" (only the call that wrote the report), "Page extraction" (all the other calls) and "Failed". When nothing matches, it shows "No AI calls match". Each exchange includes:
  - Tags and a title: which stage it belongs to, which call it is, and which web page it was for.
  - "Sent to (AI name)": the first part of what was sent to the AI. Click "Show the full prompt (12,345 chars)" to see all of it, and "Collapse" to fold it.
  - "Thought for 45s": click to expand or fold the AI's reasoning (only for models with a reasoning feature). While it is still running it shows "Thinking…".
  - The AI's raw answer. When there is none it shows "No content returned"; on an error the reason is shown in red.
  - The small text at the bottom is the model name and the time taken; while it is still writing it shows "writing…".

  ![The parts of one AI exchange](images/guide/ch10-research-log-turn.png)

Up to the 10 most recent research runs are kept per company (the run behind the current report is always kept).

#### Research from the Offer list

The "Research" column of the Offer list:

- Companies that already have a total show the score (when a "Most wanted company" is set, it shows the relative score; hovering shows "Raw score …").
- Companies that research judged to be dispatch / SES have a "Dispatch" mark in front (hovering shows "Research judged this as dispatch / SES (staffed at the client site)").
- Companies without a total yet (never researched, or researched but with no total calculated) show a **Research** button.

![The "Research" column of the Offer list](images/guide/ch10-list-research-column.png)

How to use it:

1. Click **Research** on the row you want to research. The company joins the research queue and the button changes to "Researching…".
2. You can go on clicking "Research" on other rows. Companies clicked later show "Queued #1", "Queued #2" and so on, indicating their place in line. Companies in the queue are researched one at a time, never in parallel, and the same company is never queued twice.

   ![The research queue in the list](images/guide/ch10-list-research-queue.png)

3. Each time a company finishes, the list refreshes automatically and that row shows its score.
4. When the whole queue is done, "Research complete, 3 companies" appears at the bottom right; if any failed, it shows "Research finished, 1 failed: (company name): (reason)" (when several failed, only the first is named).

   ![The message when the queue is done](images/guide/ch10-list-research-done.png)

Notes:

- The button in the list appears only when there is no total. To re-run research for a company that already has a score, go to its detail page and click **Re-run research**.
- There is currently no button to research every company at once; you have to click row by row. The queue has no "stop" button either.
- While the queue is researching a company, opening that company's "Company research" tab shows the current stage and "The research queue is researching this company; the report appears here when it is done", and the button at the top right is a grayed-out "Investigating…". At this point there is no percentage, estimated time, progress bar or "AI conversation"; when it finishes, the report appears automatically and "Research complete" pops up at the bottom right. To see detailed progress, click "Start research" on the detail page instead.
- When this company is being researched elsewhere (for example, another offer for a company with the same name is being researched) and this page cannot show that run's progress, clicking "Start research" shows "This company is already being researched. Try again later."; just wait for that run to finish.
- You can sort by research score: choose "Research score" in the list's sort options; see [8-1 Filtering and sorting](#8-1-filtering-and-sorting).
- If a company fails because the AI is not set up or the sign-in has expired, the rest of the queue is canceled too (because they would certainly fail as well). Failures for any other reason affect only that company, and the queue continues.
- The queue exists only while the app is running; after you exit the app, companies that had not had their turn are not kept, and you need to click them again.
- The summary message pops up only while you are on the Offer list page.

#### Auto research

When you turn on "Auto company research" under "Settings" → "AI model", offers added from then on automatically join the research queue above. See "Automatic processing" in this chapter for details.

### 10-3. AI analysis

AI analysis reads everything a company has sent you together: the site messages synced from OfferBox / TechOffer plus the mail assigned to this company. Then it tells you:

- **To-dos**: things you have not done yet and need to do (reply, pick a date, submit documents, take a test, attend, prepare, etc.), with deadlines and urgency.
- **Schedule**: dates and times that belong on your calendar (interviews, info sessions, various deadlines), which you check and then add to your schedule.
- **Waiting on them**: things you do not need to do anything about and are just waiting for the company to tell you.
- **Company My Page**: the URL, account and password of the company's own recruiting My Page, as written in mail or messages.
- A one-line summary of each message and each mail, shown on the "Messages" and "Mail" tabs.

So as not to list things you have already done, the AI also takes into account: the offer's current status, the reply deadline, the next action you noted, registered schedule entries that are not done yet, ES (entry sheets) not yet submitted, and replies already scheduled or sent.

AI analysis only reads and organizes; it never sends anything on your behalf.

#### Start analysis

1. Open the offer detail page and click the **AI analysis** tab.

   ![The "AI analysis" tab before any analysis](images/guide/ch10-analysis-empty.png)

2. Click **Analyze** at the top right (hovering shows "AI reads only the messages and mails it has not analyzed yet, with your schedule and the replies you sent, to find what is still open").
3. The button changes to "Analyzing…", and "AI is reading the messages and mails, this can take a while…" appears next to the heading.

   ![Analysis in progress](images/guide/ch10-analysis-running.png)

4. When it is done, the results appear right on the page.

   ![The AI analysis results page](images/guide/ch10-analysis-result.png)

You can switch to other tabs during the analysis; the results are saved and shown as usual when they come out.

When the company has neither messages nor mail, it says "This company has no messages or mail to analyze yet".

#### Analyze new and Redo all

Analysis results are saved, and from then on each run hands the AI only the messages and mail it has not read yet and updates the existing results. Once there are results, the button at the top right becomes two buttons:

- **Analyze new (3)**: the number in parentheses is how many messages and mails have not been read yet. Clicking it has the AI read only this new content, together with its earlier conclusions: it adds new to-dos and schedule entries, removes old to-dos and schedule entries that have been done, canceled or rescheduled, and updates "Waiting on them" and the overview. When the number is 0 the button is gray, and hovering shows "No new messages or mails".
- **Redo all** (hovering shows "Hand every message and mail to the AI again and analyze from scratch"): clicking it opens a confirmation titled "Analyze from scratch": "Every message and mail of this company goes to the AI again and the analysis is made anew. To-dos you confirmed stay confirmed if they are still listed. Continue?". Click **Analyze from scratch** to confirm. Use it when the results seem wrong or something was missed. After redoing everything, your "Add to schedule" and "Ignore" choices on schedule entries are kept if the same entry is listed again; to-dos added by video analysis are kept too.

  ![The confirmation before redoing the analysis](images/guide/ch10-analysis-full-confirm.png)

When there are new messages or mail not yet analyzed, a line appears below the heading: "3 messages or mails are not analyzed yet; click "Analyze new"".

![The hint when there is new content not yet analyzed](images/guide/ch10-analysis-stale.png)

While analysis is running (including when background auto analysis is working on this company), both buttons are gray.

Limits:

- Up to the first 3,000 characters of each message or mail body are read; one analysis reads about 24,000 characters of body text in total.
  - With Analyze new, older content is read first; the rest still counts as "not analyzed", so click "Analyze new" again to continue.
  - With Redo all, the newest content is kept when there is too much, and older content that was not read is also counted as analyzed and is not flagged again.
- One analysis lists at most 12 to-dos, 15 schedule entries and 5 "Waiting on them" items. Accumulated over multiple incremental analyses, at most 24 to-dos and 30 schedule entries are kept.

#### Reading the analysis results

The hint next to the heading: when something is still unhandled, it shows "3 to confirm" (unconfirmed to-dos + undecided schedule entries); when everything is handled, it shows a green "All confirmed". The "AI analysis" tab also gets the same number as a badge (hovering shows "To-dos and dates still to confirm").

The paragraph at the top marked ✦ is the **overview**: a sentence or two on where things stand and what matters most right now.

The small gray text at the bottom of the page reads "Analyzed (time) · based on 12 messages + 8 mails · AI can be wrong, check the originals", telling you when the results were produced and how much content they were based on.

#### To-dos

The number next to the "To-dos" heading is the number of unconfirmed to-dos. Each to-do is a card; unconfirmed ones come first, and the more pressing, the higher up. A card has:

![A to-do card](images/guide/ch10-todo-card.png)

- **Urgency**: "Urgent", "Normal" or "Not urgent".
- **Kind**:

  | Kind | Meaning |
  |---|---|
  | Reply | Reply to the company, choose an interview date, sign up |
  | Contact | You need to email or contact the company on your own initiative |
  | Submit | Submit documents or an ES |
  | Test | Take an aptitude test, web test, watch-a-video assignment, etc. |
  | Attend | Attend an interview, info session or casual talk |
  | Prepare | Things to prepare before a meeting |
  | Other | None of the above |

- A **title** and a sentence or two of **description** (what exactly to do, the deadline, what to bring or submit).
- **Deadline and countdown** (a small tag with ⏱), for example "⏱ 12/12 10:00 · 2d 3h left". Hover over it to see how it works. The countdown rules:
  - The original text gives a deadline: it counts down to the deadline and shows "… left". A deadline with a date but no time counts to the end of that day.
  - The company advises finishing by an earlier day (for example "strongly recommended to complete by December 25"), or there is a period before the deadline when it cannot be done: it first counts down to that earlier day and shows "advised by 12/25 · … left".
  - The original text gives no deadline at all: it only gives a guide time counted from when the to-do first appeared: 1 day for urgent, 2 days for normal, 3 days for not urgent, shown as "no deadline · best within …"; once the guide time has passed, "no deadline · waiting …".
  - The deadline has already passed: it shows "… overdue". When a deadline has passed and there is no sign you dealt with it, the AI still lists it and the description reminds you to contact the company as soon as possible.
  - With less than 1 day left, less than 12 hours left, or overdue, the tag and the card's edge become progressively more conspicuous in color. The countdown updates every minute.

Actions at the bottom of the card:

| Button | When it appears | What it does |
|---|---|---|
| The "From" line | Tells where the to-do comes from: "Mail" + date + subject, "Message" + date + its first words, or "Video" etc. + file name. When the original was deleted or assigned to another company it says it is no longer under this company | Click it to jump to the "Messages" or "Mail" tab, expand and scroll to that item and flash it; for a video or another file it jumps to the "Images / Videos" tab |
| "Open link ↗" | The original text has a link to open for this task | Opens it in a new tab |
| **AI reply** | The kind is "Reply" and the source is a message or mail the company sent | Opens the AI reply window; see [11-7 Replying, forwarding and composing](#11-7-replying-forwarding-and-composing) |
| **✦ AI mail** | The kind is "Contact"; or a to-do from video analysis whose kind is "Reply" | Opens the mail compose window and lets the AI draft it; see [11-7 Replying, forwarding and composing](#11-7-replying-forwarding-and-composing) |
| **✎ Continue draft** | A draft has already been saved for this to-do (replaces the two buttons above) | Opens the saved draft so you can keep writing |
| **📅 Add to schedule** | The to-do is not in your schedule yet. For a to-do without a date the window fills in the advised day (or today); change it to the day you plan to do it | Opens the "Check the schedule" window; see "Adding schedule entries to your schedule" below |
| **Ignore** | The to-do is still open | Nothing to do here (the AI got it wrong, or it does not apply to you): it goes into "N ignored" at the end of the list, with no countdown, and no longer counts as open or reminds you. A later analysis that lists it again keeps it ignored. Open it and click **Restore** to put it back |

When the to-do is already in your schedule, the card shows its status instead of the "Add to schedule" button:

- "✓ Added to schedule" and a "View schedule" link: you added it with the button here. Click "View schedule" to jump to the "Schedule" tab.
- "Already scheduled" (hovering shows "This company's schedule already has the same entry"): the same entry was already in your schedule.

**Finishing a to-do**

1. A to-do card has no separate confirm button. Click **📅 Add to schedule** to put it in your schedule and it is confirmed with it (from then on the schedule entry reminds you); click **Ignore** for one you do not need to do.
2. Once added to the schedule, the card folds into one line and moves under the "✓ N confirmed" group at the bottom of the list, showing "✓ Confirmed" (hover to see when you confirmed it). The "to confirm" count goes down accordingly.

   ![Confirmed to-dos folded at the bottom of the list](images/guide/ch10-todo-confirmed.png)

3. To see the content again, click "Show"; when you are done, click "Fold".
4. To put it back among the open to-dos, expand it and click **Undo** (**Restore** for an ignored one).

"Got it" is only a mark for yourself, meaning "I know about this / I've handled it". It does not notify the company and does not change the offer's status.

In later analyses:

- Analyze new: when the AI finds that an earlier to-do has been done, canceled or replaced by something new, it moves it to "N cleared by AI" below the list. Open it to see the reason and the message or mail it is based on; if the AI was wrong, **Restore** puts it back among the to-dos. To-dos you marked done yourself are not listed there.
- "Basis not found" on a to-do means that the passage the AI gave as its basis is not in the original. Please check the original.
- Redo all: if a to-do listed again is the same thing as one you confirmed before, it stays confirmed.
- After you send a reply through the app (see [11-7 Replying, forwarding and composing](#11-7-replying-forwarding-and-composing)), the app automatically runs Analyze new for this company so the reply is read in, so the corresponding to-do usually disappears on its own. This needs no switch to be turned on (but the AI must be set up).

When there is nothing unhandled, it shows "Nothing needs your attention right now".

#### Adding schedule entries to your schedule

The "Schedule" section lists the dates and times the AI found in messages and mail that have not passed yet; the number next to the heading is the number of entries. Each entry is a card:

![Schedule candidates found by the AI](images/guide/ch10-schedule-card.png)

- The type (Interview, Casual talk, Info session, Test, Aptitude test, Internship, Deadline, Other), the title, 🕒 date and time, and 📍 place (an address for in-person, the meeting platform name for online).
- A countdown (the same ⏱ tag as on to-dos).
- "Source: …": the sentence in the original text the AI based it on, so you can check it.
- Actions: "View message" / "View mail", "Open link ↗", "Ignore", **Add to schedule**.

The entries the AI finds are only candidates. They do not go into your schedule automatically; you decide on each one:

**Add to schedule**

1. Click **Add to schedule** on the schedule card (or **📅 Add to schedule** on a to-do card).
2. The "Check the schedule" window opens, saying "This is the schedule the AI drafted from the original text. Check its type, title, time and place before adding it."

   ![Checking the AI-drafted schedule entry before adding it](images/guide/ch10-schedule-check-dialog.png)

3. The window has the same form as when you add a schedule entry by hand (Type, Kind, Title, Start / End or Due, Location, Reminder, Link, Notes), prefilled from the AI's results, with "Reminder" preset to "1 h before". See [9-6 Schedule tab](#9-6-schedule-tab) for what each field means. Check it against the original text and correct anything wrong directly.
   - Deadline entries save only the date. When the original text gives a specific deadline time (for example "deadline 9:00"), a line "Due at 09:00" is added to the notes automatically.
   - When adding from a to-do, the type is preselected by the to-do's kind: "Test" to-dos preselect "Test" or "Aptitude test", "Attend" to-dos preselect "Interview" or "Info session", and everything else preselects "Deadline". Change it if it is wrong.

   ![Deadline entries: the time goes into the notes](images/guide/ch10-schedule-check-deadline.png)

4. When something in the form is wrong (for example the end time is before the start time), a red hint appears at the bottom of the window and the **Add to schedule** button cannot be clicked.
5. Click **Add to schedule** to save (the button shows "Saving…" while saving); click **Cancel** to do nothing.
6. After saving, the window closes:
   - The schedule card folds into one line showing "✓ Added to schedule" and a "View schedule" link.
   - The to-do is marked "✓ Done" at the same time and its card folds into the done group; its title line shows "✓ Added to schedule" and a "View schedule" link, and the "📅 Add to schedule" button disappears. From then on the schedule entry reminds you; the entry itself is not marked done. To put the to-do back on the list, click "Show" and then "Undo".
   - The entry appears on this company's "Schedule" tab.

   ![Added and ignored schedule entries](images/guide/ch10-schedule-added.png)

**Ignore and restore**

- For an entry you do not need, click **Ignore**: the card folds into one line showing "Ignored" and no longer counts toward "to confirm".
- To bring it back, click **Restore** on the same line.

**Other cases**

- The card shows "Already scheduled": your schedule already has the same entry (for example, you added it by hand earlier), so there is no need to add it. The card has no "Add to schedule" button and does not count toward "to confirm".
- Entries whose time has already passed are not shown.
- The AI does not list canceled dates or candidate dates that have not been decided yet.

#### Waiting on them

"Waiting on them" lists the things where you now only need to wait for the company to tell you (for example waiting for interview results, or for the company to send candidate dates). The number next to the heading is the number of unconfirmed items.

- After reading one, you can click **Got it** on the right of that line; the line fades, moves toward the end and shows "✓ Confirmed".
- Click **Undo** to take it back.
- For something you no longer need to wait for, click **Ignore**: the line shows "Ignored" and moves to the end; click **Restore** to take it back.

If a later analysis finds that what you were waiting for has come through, it removes the item from the list.

![The "Waiting on them" list](images/guide/ch10-waiting.png)

#### Company My Page

If a message or mail contains the login details for the company's own recruiting My Page (a site where you log in to sign up for events, submit an ES and check your selection progress), the analysis results include a "Company My Page" section listing the "URL", "Account" and "Password" the AI read (items it did not read are not shown; the URL can be clicked to open it in a new tab).

![Company My Page login details read by the AI](images/guide/ch10-mypage-block.png)

This information is not written into the Company My Page card on Overview automatically; you need to confirm it:

- "✓ In the card" after an item means the card already has this value.
- Items that are missing from the card or different have a **Fill in** link after them; clicking it writes only that item into the card. When the card already has a different value, "Card differs" is also shown, and hovering shows "The Company My Page card has: …".
- **Fill all into My Page card** at the bottom right (hovering shows "Write the URL, account and password the AI read into the Company My Page card on Overview (replacing what is there)"): writes all the differing items at once. When every item is already in the card, this button is not shown.
- "View message" / "View mail": jumps to the original item that contains this information.
- When filling in succeeds, "Filled into Company My Page" appears at the bottom right.

> [!WARNING]
> Filling in overwrites the values already in the card. The AI may copy characters wrong, so check the account and password against the original text before filling them in. Accounts for job platforms such as OfferBox and TechOffer themselves, and accounts for aptitude test or web test sites, are not read into this section.

#### When analysis runs automatically

- After you send a reply (mail or site message) through the app, Analyze new runs automatically for that company.
- When you turn on "Auto-analyze mail and messages" under "Settings" → "AI model", analysis runs automatically whenever new messages or mail come in. See "Automatic processing" in this chapter for details.
- When a video analysis finishes, the things the video asks you to do are added to the company's to-dos automatically (messages and mail are not reread).

Otherwise, you need to click "Analyze" or "Analyze new" yourself. There is currently no manual button to analyze every company at once; only the "Auto-analyze mail and messages" switch does that.

If background auto analysis happens to be working on this company when you open the "AI analysis" tab, "The global analysis is working on this company…" appears next to the heading and the buttons are temporarily disabled. When it finishes, "Global analysis finished: N companies updated" appears at the bottom right (with failures, it reads "…, N failed").

![Background auto analysis working on this company](images/guide/ch10-analysis-global-busy.png)

### 10-4. Messages tab

The "Messages" tab shows the site messages between you and this company on OfferBox / TechOffer.

#### Where messages come from and when they update

- Messages come only from syncing with the job sites: when you click "Sync now" or a scheduled sync runs, the app reads each company's message threads and saves new messages. See [7-1 Syncing from a job site (OfferBox / TechOffer)](#7-1-syncing-from-a-job-site-offerbox--techoffer) for how to sync.
- Offers added by hand, or offers whose messages have not been synced yet, have no messages; the tab only shows "No messages yet. They appear here after syncing from OfferBox / TechOffer".

  ![The "Messages" tab with no messages](images/guide/ch10-messages-empty.png)

- Each sync only adds new messages; saved ones are not duplicated.
  - OfferBox: companies whose selection is still in progress are checked for new messages on every sync; companies that have finished are read only once.
  - TechOffer: a company is read only when the list shows a message newer than the saved ones; companies that have finished and have already been read are not read again.
- When a sync brings a new message from the company, the "Progress log" on the company's Overview gains an entry "(site name): N new message(s)".
- Site messages you send through the app appear here right away (the sender shows as "Me").
- Mail is not here; it is on the "Mail" tab.

> [!NOTE]
> When syncing, the app opens each company's message thread (OfferBox) or offer page (TechOffer) in the Chrome used for syncing to read the content, so these messages become read on the job site. The "Unread" marks in the app are tracked separately and are not affected.

#### What is on the page

The number next to the tab name is the total number of messages; when there are unread messages, a conspicuous number badge is added as well (hovering shows "Unread messages").

![Overall layout of the "Messages" tab](images/guide/ch10-messages-tab.png)

The line at the top of the page:

- "Messages" and the total number of messages; with unread ones, it shows "3 Unread".
- **Mark all as read**: appears when there are unread messages. Clicking it marks all of this company's messages as read, and "Marked 3 messages as read" appears at the bottom right.
- **✎ New message** (hovering shows "Contact this company through the job site’s messages; AI can draft it"): only offers synced from OfferBox / TechOffer have it, and the company must already have at least one message (while "No messages yet" is shown, there is no such button). Click it to write a new site message to the company on your own initiative; for the flow, see [11-7 Replying, forwarding and composing](#11-7-replying-forwarding-and-composing).

If there are saved drafts, or site messages waiting to be sent or already sent, a "Drafts & sending" area also appears below the top line; see [11-7 Replying, forwarding and composing](#11-7-replying-forwarding-and-composing).

Below is a timeline grouped by date, newest at the top. Each date has a line (the date, and a relative time such as today or N days ago; "Date unknown" when the date cannot be read), with that day's messages below it. Each message is a card:

- On the left is the time it was sent (not shown when the site gave only a date).
- The sender (when there is no name, the company shows as "Company" and you show as "Me") and the message's category tag (only when the site gives a category).
- An "Unread" tag: you have not looked at this message yet.
- **▾ Show original** / **▴ Hide original**: expands or folds the full message.
- **AI reply** (hovering shows "Say what you want to reply and let AI draft it; it is sent only after you confirm (and can be timed)"): only on messages from the company. Click it to have the AI draft a reply to this message; for the flow, see [11-7 Replying, forwarding and composing](#11-7-replying-forwarding-and-composing).

Messages are folded by default:

- A message that has been through AI analysis shows, when folded, a small box marked "✦ AI" containing:
  - The AI's one-line summary of the message.
  - "Handle in AI analysis ›": jumps to the "AI analysis" tab.
  - The to-dos produced by this message (kind, title, countdown or "✓ Confirmed") and schedule entries (type, title, time; added ones show "✓ Added to schedule"; ignored entries are not shown). For items whose title has a dotted underline, hovering shows "Show it in the text", and clicking expands the original and scrolls to the sentence the AI based it on, which is highlighted; clicking an item without an underline jumps to the "AI analysis" tab.
- A message that has not been through AI analysis shows the first few lines of its body when folded.
- You can also click the folded content area to expand the original (hovering shows "Show original").

![A folded message card with the AI summary](images/guide/ch10-message-card-folded.png)

When expanded, URLs in the body can be clicked, and the sentences the AI's to-dos and schedule entries are based on are highlighted with a background color.

![Expanding the original and locating the sentence the AI used](images/guide/ch10-message-card-expanded.png)

#### Unread marks

- Messages from the company that are saved for the first time during a sync are "Unread"; messages you sent yourself are never unread.
- Three ways to mark a message as read: click the message card; click its "Unread" tag (hovering shows "Mark as read"); or expand its original text. You can also use **Mark all as read** at the top to handle them all at once.
- Once marked as read, there is no way in the interface to set it back to unread.
- The unread count shows in three places: the badge on the "Messages" tab, the "New messages N" mark under this company's name in the Offer list (hovering shows "N unread messages"; clicking goes straight to the Messages tab; see [8-2 Each column of the table](#8-2-each-column-of-the-table)), and the "Companies to deal with" area on the Overview page.
- The Offer list also has "New mail N" and "To-dos N" marks, which go to the "Mail" and "AI analysis" tabs respectively. The hover text of "To-dos N" is "N to-dos or schedules of the AI analysis not dealt with yet".

![Unread and to-do marks in the Offer list](images/guide/ch10-list-unread-tags.png)

### 10-5. Video and audio analysis

Info session recordings, interview audio and similar files uploaded to the "Images / Videos" tab can be summarized by the AI. It works in two steps: first the speech is turned into text on your own computer, then the transcript is handed to the AI chosen in Settings for summarizing. Only the transcript is sent to the AI; the video and audio files themselves are never uploaded anywhere.

#### Supported files

| Type | Formats | Size limit |
|---|---|---|
| Video | MP4, WebM, MOV, MKV | 4 GB |
| Audio | MP3, M4A, WAV, OGG, WebM | 4 GB |

For uploading, grouping and deleting, see [9-7 Images / Videos tab](#9-7-images--videos-tab). Images cannot be analyzed by the AI.

#### Start analysis

1. Open the **Images / Videos** tab of the offer detail page.
2. Videos and audio files that have not been analyzed yet have a **✦ AI analysis** button on the thumbnail. Clicking it opens the player window and starts the analysis right away.

   ![The "✦ AI analysis" button and the "✦ Analyzed" mark on thumbnails](images/guide/ch10-media-thumbs.png)

   - You can also click the thumbnail first to open the player window, read the explanation on the right, and then click **✦ AI analysis** inside. The explanation reads: "The speech is first transcribed on this computer (model small, downloaded automatically on first use), then the AI chosen in Settings works out what it is about. Only the transcript is sent to the AI; the video never leaves this computer."

   ![The player window of a video not yet analyzed](images/guide/ch10-media-viewer-start.png)

3. "Analysis started; transcribing may take a few minutes" appears at the bottom right. The right side of the window shows the current stage and progress:

   | Display | Meaning |
   |---|---|
   | Queued, waiting for another video to finish transcribing… | Only one file can be transcribed at a time; the others wait in line |
   | Downloading the speech recognition model small… | Downloads the speech recognition model on first use, with a percentage |
   | Loading the speech recognition model… | Loads the model into memory |
   | Transcribing the speech… | Turns the speech into text, with a percentage |
   | The AI is reading the transcript… | The transcript has been sent to the AI; waiting for the summary |

   ![Video analysis in progress](images/guide/ch10-media-running.png)

4. When it finishes, the results appear on the right, and the button on the thumbnail becomes a "✦ Analyzed" mark. The same applies if you closed the player window partway: when the analysis finishes, the thumbnail changes to "✦ Analyzed" automatically, without refreshing the page.

Notes:

- Speech recognition uses the small model, which only needs to be downloaded once (about 484 MB) and is saved in `backend/data/whisper/`. Downloading requires access to huggingface.co. The Settings page currently has no option to change the speech model.
- Transcription maxes out your computer's processor, so the computer may slow down meanwhile.
- The analysis runs in the background, so you can close the player window and do something else; when you open the file again, it shows the progress or the results.
- To stop partway, click **Stop** next to the progress; "Stopped" appears at the bottom right. A queued file is cancelled within about half a second; transcription stops after the current short segment ends; while the model is downloading, it waits for the download to finish before stopping.
- If you click **Stop** once it has reached "The AI is reading the transcript…", the message "The AI is already analyzing and cannot be interrupted: the run stops when it answers, and that answer is not saved" appears: after the AI answers, the analysis stops, this result is not saved, and nothing is added to the to-dos.
- After stopping, any transcript already completed is kept.

#### Viewing the results

The player window's title is the file name. On the left is the player, with the file name below it (click to open the original file in a new tab) and a "Group" drop-down (only if you have created groups). On the right is the analysis, on three tabs (the third, "Interview score", is described under [Interview score](#interview-score) below):

![Video analysis results (top half)](images/guide/ch10-media-result.png)

**Analysis**

- The video type (such as 会社説明会 or 社員インタビュー) and a summary.
- "What you need to do": things the video explicitly asks you to do, for example "those who wish to enter the selection should contact us separately by email". Each item has a title, a deadline (only if the video mentioned one) and what exactly to do, up to 6 items.
  - These are added automatically to the to-dos on this company's "AI analysis" tab, and once added show "✓ Added to to-dos". Over there, these to-dos have a "View video" link.
  - Items that require contacting the company have a **✦ AI mail** button next to them; click it to have the AI draft the mail; for the flow, see [11-7 Replying, forwarding and composing](#11-7-replying-forwarding-and-composing). Once the to-do is confirmed, the button is no longer shown.
- "Key points": listed in the order they come up, up to 12.
- "Worth noting": things to pay attention to, such as things to prepare, conditions to confirm, risks or highlights, up to 6.
- "Questions to ask": questions you can ask the company in an interview or casual talk, up to 6.
- The small text at the bottom reads "Transcribed by small · analyzed by (AI model name) · (time)".

![Video analysis results (bottom half)](images/guide/ch10-media-result-2.png)

The times in front of key points and to-dos (such as 12:34) can be clicked; the player jumps to that part of the video and starts playing (hovering shows "Click a time to jump to that part of the video").

**Transcript** (the number on the tab is the number of sentences)

- At the top are "Language: ja" (the detected language), "Length 45:12" and a **Copy transcript** button. Click it to copy the whole transcript (with a time on each line); "Transcript copied" appears at the bottom right.
- Below is the transcript sentence by sentence; the time in front of each sentence can also be clicked to jump.

![The "Transcript" tab of the video analysis results](images/guide/ch10-media-transcript.png)

There are also two buttons at the top right:

- **↻ Analyze again** (hovering shows "Keeps the transcript and only asks the AI again (after changing the AI or the language)"): does not transcribe again, only has the AI summarize again, which is faster.
- **Transcribe again** (hovering shows "Transcribes again with the local speech model (small), then analyzes"): redoes everything starting from speech-to-text.

> [!NOTE]
> Speech recognition makes mistakes, especially with proper nouns such as company names and program names; numbers and dates can also be misheard. For anything important, go back to that point in the video and check. When a transcript is very long (more than about 3 hours of speech), the later part is not handed to the AI.

Analyzed videos are also used as reference material by company research: when you re-run research, the AI reads the summaries and key points of this company's analyzed videos.

When you delete a video or audio file, its AI analysis is deleted with it (the delete confirmation says "The AI analysis of a video is deleted with it"); any analysis in progress stops.

#### Interview score

When the file is a recording of an interview you took part in (or a mock interview), the AI can score it as an interviewer would. A video not analyzed yet has an **"✦ Interview score"** button on the right (next to "✦ AI analysis"); for an analyzed one, switch to the **"Interview score"** tab and click **"✦ Score this interview"**. Videos and recordings among the "Other materials" of the ES page work the same way.

- Without a transcript, the file is transcribed on this computer first; with one, it is scored right away. The score is saved apart from the "Analysis" tab, and neither overwrites the other.
- For a company's video, what the app knows of the company (the posting, messages and mails, the analyses of its other videos, the timeline ...) goes along, to judge your motivation and fit; when its status is "Rejected", the AI also says whether this interview was likely the round you were turned down in.

The score shows:

- **The overall score** (0–100: green from 80, orange 65–79, red below 65), a one-line verdict and a summary.
- **Skills**: conclusion first and logic, concreteness, answering the question asked, motivation and company knowledge, self-analysis and consistency, enthusiasm, Japanese and keigo, reverse questions; each 1–5 with the reasons (skills the recording does not show are left out).
- **What fell short, and how to fix it**: worst first, quoting what you said, each with a fix; up to 6.
- **Question by question**: each main question of the interviewer, the gist of your answer, its score and a comment; expand "A better answer" for a model answer.
- **What went well** and **To prepare before the next interview**.

Times (such as 3:25) can be clicked to jump to that point of the video. The number on the tab is the overall score. **"↻ Score again"** at the top right keeps the transcript and only has the AI score it again.

> [!NOTE]
> Speech recognition tells no speakers apart: the AI works out from the content which lines are the interviewer's questions and which are your answers, and fillers like "eto" or "ano" are mostly dropped. So only what was said is scored, not expressions, eye contact, tone or fillers. When the recording is not an interview (a company briefing, say), the AI says so and gives no score.

### 10-6. Automatic processing

Under "Settings" → "AI model" there are two switches, each with an "Off" and an "On" button. Click either one to switch to it, and "Saved" appears at the bottom right (turning on "Auto-analyze mail and messages" first opens a confirmation box). Both switches are "Off" by default.

![The two automatic processing switches on the Settings page](images/guide/ch10-auto-switches.png)

| Switch | When on |
|---|---|
| Auto-analyze mail and messages | Runs AI analysis automatically when new site messages or new mail come in |
| Auto company research | Runs company research automatically for offers added after it is turned on |

> [!IMPORTANT]
> Automatic processing only works while the app is running (the terminal window that started the app is open). You can close the browser page, but nothing runs after the app exits, and research runs that had not had their turn are not made up at the next start. While the app runs, it checks for work to do about every 30 seconds.

#### Auto-analyze mail and messages

- **When it triggers**: whenever any company has messages or mail the AI has not read yet, for example when a job site sync brings new messages, fetching mail brings new mail, or you assign a mail to a company. New content from both manual and scheduled syncs counts.
- **What it does**: runs "Analyze new" once for every company with new content, up to 3 companies at a time, with one AI call per company. The results are exactly the same as when you click "Analyze new" by hand: it updates the to-dos, schedule entries and "Waiting on them" on each company's "AI analysis" tab, and the "To-dos" numbers in the Offer list and on the Overview page update accordingly.
- **When you turn it on**: clicking **On** first opens a confirmation box warning that every company with mail or site messages not analyzed yet will be analyzed right away and that this costs API usage; it is turned on only after you click **On** to confirm (see [6-6 AI model](#6-6-ai-model)). If some companies already have messages or mail not yet analyzed (including companies that have never been analyzed), analysis of those companies starts within about 30 seconds. If you have many companies, the first round makes a lot of AI calls, so keep an eye on the cost.
- **On failure**: after the analysis of a company fails (for example because the AI is not set up), it is not retried every 30 seconds; it is tried again only when new messages or mail come in, or after the app restarts. You can also go to that company's "AI analysis" tab and click "Analyze new" by hand.
- **When one run cannot read everything**: when a company has too much new content to read in one go (see the limits above), the rest likewise waits until new content comes in again before it is analyzed automatically, or until you click "Analyze new" by hand.
- **Output language**: uses the "AI output language".

#### Auto company research

- **When it triggers**: offers added after you turn on the switch, whether synced in or added by hand. Offers that already existed when you turned the switch on are not researched automatically; for those, click "Research" on each row of the Offer list.
- **Conditions**: the offer's status is still in progress (Reviewing, In selection, On hold, Offered), and the company has no research report yet. Companies that already have a report are not researched again.
- **What it does**: adds qualifying offers to the research queue. This is the same queue as when you click "Research" in the Offer list, and companies are processed one at a time. In the Offer list you can see "Researching…" and "Queued #N".
- **On failure**: failed companies are not retried automatically. You can go to their detail page and click "Start research", or click "Research" in the list again.
- **Output language**: uses the "AI output language".

> [!WARNING]
> One sync can bring in many new offers, and each one gets a full research run (a few minutes each, using the corresponding amount of AI usage). Try a few by hand first to understand the cost before turning on this switch.

### 10-7. When the AI fails

When an AI feature fails, a red message pops up at the bottom right stating the reason. Failures do not damage existing data: when research fails the old report stays as it is, and when analysis fails the old analysis results stay as they are.

![The red message at the bottom right when the AI fails](images/guide/ch10-error-toast.png)

#### Company research

| Message | Cause and what to do |
|---|---|
| "DeepSeek API key is not set. Enter it on the Settings page, or set the DEEPSEEK_API_KEY environment variable." | The API key has not been entered yet. Enter it on the Settings page; see [6-6 AI model](#6-6-ai-model) |
| "Not signed in to …. Sign in on the Settings page, or pick another AI." | The selected AI has not been signed in yet. Sign in on the Settings page |
| "The … sign-in has expired. Sign in again on the Settings page." | The sign-in has expired. Sign in again on the Settings page, then research again |
| "DeepSeek Search is unreachable right now. Check your network and try again in a few minutes." | None of the searches succeeded. Check your network and try again in a few minutes |
| "… web search is not available right now. Check your network or quota and try again in a few minutes." | Same as above; your account's quota may also have run out |
| "DeepSeek returned (number): …" / "… returned (number): …" | The AI service rejected the request; what follows is the reason it gave. Common causes are a wrong API key, an insufficient balance or too many requests. Deal with the cause and try again |
| "Cannot reach DeepSeek: …" / "Cannot reach …: …" | The network cannot reach the AI service. Check your network or proxy and try again |
| "No web pages about this company were found, so no result was saved. Check that the company name is correct." | The company could not be found. Check whether the offer's company name is misspelled or too abbreviated, change it to the official name and try again |
| "The AI could not read anything from the pages found (rate limit or a broken connection), so no result was saved and the previous one is kept. Please try again later." | Pages were found, but the AI could not read a single one. Try again in a while |
| "DeepSeek returned invalid JSON. Please try again." / "… returned invalid JSON. Please try again." | The AI's answer was in the wrong format (the app has already asked again once automatically). Just try again |
| "The DeepSeek answer was cut off (it hit the server's output limit), even after a retry. Try a non-thinking model or try again later." / "The … answer was cut off (it hit the output limit), even after a retry. Try again later or pick another model." | The AI's answer was too long and got cut off. Try again later, or switch to another model in Settings |
| "A background check for this company is already running" | You clicked "Clear research" while this company was being processed by the list queue or auto research. Wait for it to finish before doing that |
| "Research failed: …" | Some other unexpected error; what follows is the details. Try again; if it keeps happening, export the AI log and report it |

Other points:

- During research it is normal for some pages not to open, or for the AI to fail to read some pages; they are skipped automatically and do not count as a failure. Pages with no extracted content are shown in gray under "Sources". PDF files are not read.
- To find out why a research run failed: click **AI log (N)** at the top right of the card and pick the run whose status is "Failed" in the drop-down; the red text is the reason. Use the "Failed" filter to see which AI call went wrong.

  ![Viewing the failure reason in the AI log](images/guide/ch10-research-log-failed.png)

- Clicking "Start research" shows "This company is already being researched. Try again later.": the company is being researched elsewhere; try again after that run finishes.
- Failures in auto research or the list queue only pop up one summary message on the Offer list page. If you did not have the list page open at the time, check that company's "AI log".
- The report came out but has no total (shows "—"): no verifiable new-grad monthly pay was found. Check whether any numbers were excluded under "Number check", or re-run the research after a while.
- The report is clearly about a different company with the same name: change the offer's company name to the full official name, add the position, location and other details, and re-run the research.

#### AI analysis

| Message | Cause and what to do |
|---|---|
| "This company has no messages or mail to analyze yet" | There is nothing to read. Sync the job sites first, or assign mail to this company |
| "The AI returned no analysis. Please try again" | The AI's answer was empty or in the wrong format. Click again; new messages and mail are not wrongly marked as analyzed |
| "This company is being analyzed right now, please wait" | This company is being analyzed (for example by auto analysis). Wait a few tens of seconds |
| "This to-do is no longer in the analysis (it may have just been regenerated). Please reload the page" | The to-do you acted on was updated in the background. Reload the browser page |
| "This schedule is no longer in the analysis (it may have just been regenerated). Please reload the page" | Same as above |
| "This line is no longer on the waiting list (the analysis may have just been regenerated). Please reload the page" | Same as above |
| "This to-do has no date, so it cannot go on the calendar" | This to-do has no date. Add it by hand on the "Schedule" tab |
| The same AI setup, sign-in and network messages as for company research | Handle them as in the table above |

When the results are wrong:

- A to-do or schedule entry is missing, or the content is clearly wrong: click **Redo all** to have the AI reread everything.
- A date or time is wrong: go by the original text. Correct it in the "Check the schedule" window when adding it to your schedule.
- A to-do is actually already done: just click "Got it" to fold it away.

#### Video and audio analysis

On failure, the right side of the player window shows in red "Analysis failed: (reason)".

![The message when video analysis fails](images/guide/ch10-media-failed.png)

| Reason | What to do |
|---|---|
| "The speech recognition model could not be downloaded (huggingface.co must be reachable): …" | Check your network, make sure huggingface.co is reachable, and try again |
| "This video has no sound to transcribe" | The file has no audio track and cannot be analyzed |
| "No speech was recognized in this video" | No speech was recognized (there may be only music or noise). Clicking **✦ AI analysis** again later redoes everything starting from transcription |
| "Could not read this video: …" | The file is damaged or the format is not supported. Upload it again in another format |
| "This video is being analyzed right now, please wait" | This file is already being analyzed; wait for it to finish |
| AI setup, sign-in and network messages | Handle them as for company research. In this case "The transcript is saved, so you can analyze again right away" is also shown: once the AI problem is fixed, click **↻ Analyze again**; there is no need to transcribe again |
| "Analysis failed: …" | Other errors. Try again; if that still does not work, try **Transcribe again** |

Messages when uploading:

- "Only PNG / JPEG / GIF / WebP / BMP images, MP4 / WebM / MOV / MKV videos and MP3 / M4A / WAV / OGG / WebM audio are supported": the file format is not supported.
- "Videos and audio files must be 4 GB or smaller": the file is too large.

---

## 11. Mail

The "Mail" feature connects your Gmail mailbox to Offer Tracker: it reads the mails in your inbox, sorts them by company, lets you read them as a timeline on each company's details page, and lets you reply, forward and write new mails right here (you can have AI draft them, and you can schedule them).

Mail shows up in three places:

| Where | What it is for |
|---|---|
| The "Mail" page in the left menu | Fetching mail, assigning mail to companies, searching, reading, replying / forwarding / composing, managing drafts and scheduled mail |
| The "Mail" tab of the offer detail page | Reading all of this company's mail as a timeline, drafting replies with "AI reply", writing new mail to this company |
| The "Messages" tab of the offer detail page | Replying to messages on the job sites (OfferBox / TechOffer); it works the same way as an AI mail reply |

![The Mail page as a whole](images/guide/ch11-overview.png)

> [!IMPORTANT]
> When you click "Send" or "Confirm and send" here, the mail is **really sent from your Gmail to the other party**, and it cannot be recalled once it has gone out. By default you can click "Undo" only within 5 seconds after sending. Please read the "Things to keep in mind" section at the end of this chapter first.

### 11-1. Before you start

To use mail, you first need to enter your Gmail address and an "app password" on the Settings page; see [6-4 Gmail](#6-4-gmail). Reading mail and sending mail use the same address and password.

If you have not set it up yet, the "Mail" page shows the following:

- At the very top of the page there is a notice, "Gmail is not set up yet. Enter the address and an app password in Settings first.", with an **Open Settings** button on the right that takes you to the Settings page.
- The **First fetch** button in the upper right is grayed out and cannot be clicked.
- Clicking **✎ Compose**, or "Reply", "Reply all" or "Forward" in any mail, does not open the editor; it only shows a red message in the lower right: "Gmail is not set up yet. Enter the address and an app password in Settings first".

![The Mail page when Gmail is not set up](images/guide/ch11-not-configured.png)

The following features need some extra preparation:

| Feature | Also needs |
|---|---|
| AI reply, AI-drafted mail, AI learning your writing habits | AI must be configured first; see [6-6 AI model](#6-6-ai-model) |
| Having AI fill in your name, school and faculty/department automatically | Fill them in under "Basic information" on the entry sheet (ES) page; see [14-4 The "Basic information" section](#14-4-the-basic-information-section) |
| Replying to messages on the job sites | This company's offer must have been synced from OfferBox or TechOffer; see [7-1 Syncing from a job site (OfferBox / TechOffer)](#7-1-syncing-from-a-job-site-offerbox--techoffer) |

### 11-2. Fetching mail

Fetching mail reads the mails in Gmail into this app. What is read is stored on your own computer.

#### First fetch

1. Open **Mail** in the left menu.

   ![On first use, the button in the upper right is "First fetch"](images/guide/ch11-fetch-first-button.png)
2. Click **First fetch** in the upper right (hovering over the button shows "Reads every mail in the inbox").
3. A progress notice with a spinning icon appears at the top of the page, the button text changes to "Fetching…", and a red **Stop** button appears to the left of it. The progress notice shows these steps in order:

   | Progress notice | Meaning |
   |---|---|
   | "Connecting to Gmail…" | Logging in to Gmail |
   | "Reading every mail in the inbox. A big inbox can take a long time; you can stop at any point and the next fetch carries on…" | Starting to read the whole inbox |
   | "Checking the inbox… done/total" | First checking which mails have not been read in yet |
   | "Reading mails… done/total" | Downloading the mails not read in yet |
   | "Syncing read / archived states from Gmail…" | Bringing over the read and archived states from Gmail (only appears when "Sync with Gmail" is on) |
   | "Checking Gmail’s Sent folder… done/total" | Checking which mails in Gmail's "Sent" have not been read in yet |
   | "Reading the mails you sent… done/total" | Downloading the mails you sent from Gmail |

   ![The progress notice while fetching mail](images/guide/ch11-fetch-progress.png)
4. When it finishes, the result appears in the lower right, for example "Done: 120 new, 35 assigned automatically"; when the inbox has no new mail it shows "Done: no new mail". The list refreshes by itself. The "new" count here covers only received mails, not those read in from "Sent".

   ![The result notice after fetching](images/guide/ch11-fetch-done.png)
5. Once the inbox has been read, the button in the upper right becomes **Fetch new mail**, and "First fetch" is no longer shown.

Scope and limits of the first fetch:

- It reads every mail in your Gmail **inbox**, with no upper limit on the number. Old mails that have been archived (not in the inbox) and spam are not read.
- It reads from the newest mail toward older ones, so if you stop partway, the newest mails are already in.
- Only the text of each mail is stored, up to the first 20000 characters of the body; HTML mails are converted to plain text (link addresses are kept in the text).
- Attachments themselves are not stored; only their file names and sizes are recorded. You download them when you need them (see "Viewing and downloading attachments" below).
- For a mail larger than 8 MB in total, only the sender, subject, time and similar information are stored; neither the body nor the attachment information is kept.
- The same mail is never stored twice, and mails already read in are not downloaded again.
- After the inbox has been read, Gmail's "Sent" is also read (again with no upper limit), so the mails you sent are stored too (they appear in the "Sent" tab and are used for AI learning your writing habits).
- When "Sync with Gmail" is on (the default), whether a fetched mail is read or unread matches its state in Gmail. For the rules when it is off, see the next section.
- Mails from excluded senders are also read in, but go straight into "Excluded" (see "Excluding senders" below).
- At the end, the app automatically tries to assign the mails to companies (see "Assigning mail to companies" below).

#### Stopping partway

Click the red **Stop** while fetching. It stops after the current small batch is read, and the lower right shows "Stopped: … new, … assigned automatically; fetch again to carry on". The mails already read in are kept and assigned automatically as usual; when you click the fetch button again, the mails you already have are not downloaded again, and it carries on with the ones not yet read in.

![The notice after stopping partway](images/guide/ch11-fetch-stopped.png)

#### Fetching new mail

After the first fetch, whenever you want to check for new mail:

1. Open the **Mail** page.
2. Click **Fetch new mail** in the upper right (hovering over it shows "Reads only the mails that arrived since the last fetch").

   ![After the first fetch, the button becomes "Fetch new mail"](images/guide/ch11-fetch-new-button.png)
3. The progress notice shows "Reading the mails that arrived since the last fetch…". The rest works the same as the first fetch, except that only mails that arrived since the last fetch are read (both the inbox and "Sent"), so it is usually quick.

If you have already started a fetch in another browser tab, clicking the button again does not start a second one; the page simply shows the progress of the one that is running.

#### Scheduled fetch

In the "Gmail" card on the Settings page, change "Scheduled fetch" from "Off" to an interval, and the app runs "Fetch new mail" automatically at that interval. The available intervals are: Every 30 min, Every 1 h, Every 2 h, Every 3 h, Every 6 h, Every 12 h, Every 24 h. After you pick one, "Saved" appears in the lower right, and "Next run: time" is shown next to the dropdown. For details, see [6-4 Gmail](#6-4-gmail).

![Turning on scheduled fetch on the Settings page](images/guide/ch11-schedule-fetch.png)

- The scheduled fetch reads only new mail, so **you must first do one "First fetch" by hand**; otherwise it does not run (the Settings page shows "No mail has been fetched yet: fetch once by hand on the Mail page first, then the scheduled fetch starts.").
- It also does not run when no Gmail address and app password are saved (the Settings page shows "No Gmail account and app password is saved, so the scheduled fetch will not run.").
- It runs only while the app is running.
- When a scheduled fetch fails, no popup appears; the reason is shown in red text in the "Gmail" card on the Settings page ("Fetching mail failed at time: reason. Sending mail uses the same login; once fixed, click Test connection to check"). A failed manual fetch leaves the same record here; it disappears after any later fetch succeeds, or after "Test connection" succeeds.

> [!TIP]
> If you turn on "Auto-analyze mail and messages" in Settings, every time new mail is fetched, AI analysis runs automatically for the companies that got new mail; see [10-6 Automatic processing](#10-6-automatic-processing).

#### When fetching fails

When fetching fails, a red message appears in the lower right. Common ones:

| Message | What to do |
|---|---|
| "Could not log in to Gmail: check the address and the app password (2-Step Verification must be on; this is not your Google account password)" | Check the address and app password on the Settings page, then click "Test connection" to confirm |
| "Cannot reach Gmail: …" | Check your network and try again |
| "Reading mail failed: …", "Fetch failed: …" | Click the fetch button again later. Mails read in before the failure are kept and are not downloaded again |

![The red message when fetching fails](images/guide/ch11-fetch-error.png)

### 11-3. Does fetching mail change Gmail?

Fetching mail itself is read-only: it does not delete or move mails in Gmail, and it does not mark mails as read.

However, **the actions you take yourself** in this app are synced to Gmail. The "Sync with Gmail" switch in the "Gmail" card on the Settings page is "On" by default, and when it is on:

| What you do in this app | What changes in Gmail |
|---|---|
| Open an unread mail / click "Mark all as read" / assign, remove, or ignore an unread mail | These mails become read in Gmail too |
| Click "Mark as unread" | Becomes unread in Gmail too |
| Click "Archive" | The mail leaves the Gmail inbox (it is still in "All Mail") |
| Click "Move to inbox" | The mail returns to the Gmail inbox |
| Click "Delete" | The mail moves to the Gmail trash |
| Assign a mail to a company (when "Company labels" is on) | The mail gets a label named after the company in Gmail |

![The "Sync with Gmail" and "Company labels" switches on the Settings page](images/guide/ch11-gmail-sync-settings.png)

About company labels:

- The "Company labels" switch is also "On" by default. When "Sync with Gmail" is off, this switch is grayed out and cannot be changed.
- The label name is the company name itself (labels that earlier versions created under `OfferManager/` are renamed to the company name at the next sync); a "/" in the company name is replaced with the full-width "／". Mails you sent that are filed under a company get the label too.
- When a mail is moved to another company, or a company is renamed, the label in Gmail changes with it; when a mail is taken out of a company (or leaves the company because its sender was excluded), the label is removed.
- After you set "Company labels" to "Off", no new labels are added, and the labels already in Gmail stay as they are.

In the other direction, changes in Gmail are brought into this app at the next fetch (not by a fetch that was stopped partway):

- If you mark a mail as read or unread in Gmail, it changes here too (only for mails still in the Gmail inbox).
- If you archive a mail or move it back to the inbox in Gmail, the "Archived" mark here changes too.
- Mails you **delete** in Gmail are not deleted here; they are only shown as "Archived".
- For a mail you have just changed in this app that has not yet been written to Gmail, the change made here wins.

These changes are written to Gmail automatically in the background, usually soon after you act; if Gmail cannot be reached at that moment, it retries automatically about 1 minute later until it succeeds. The reason for a sync failure is shown in red text on the Settings page ("Syncing to Gmail failed at time: reason (it is tried again by itself)"). For an explanation of the switch, see [6-4 Gmail](#6-4-gmail).

After you set "Sync with Gmail" to "Off":

- All of the actions above take effect only in this app, and nothing changes in Gmail; fetching mail no longer brings over the read and archived states from Gmail either.
- The unread rule becomes: all mails read in by the first fetch count as read, and every mail newly fetched after that counts as unread.
- "Delete" only removes the mail from this app, and the original in Gmail is left alone. The confirmation dialog and the message say so as well (see "Deleting mail" below).
- Read, unread, and archive changes made while it is off are remembered; when you set it back to "On" later, these changes are written to Gmail. Deletions made while it was off are not carried over.

### 11-4. Layout of the Mail page

From top to bottom, the "Mail" page has: the notice bar (when Gmail is not set up), the fetch progress bar (while fetching), the toolbar, and the mail list.

#### Toolbar

The toolbar has these controls (when the window is not wide enough, the toolbar wraps into two rows):

| Control | Description |
|---|---|
| **✎ Compose** | Write a new mail; see "Replying, forwarding and composing" below |
| Category tabs | Eight tabs: "To assign", "Assigned", "Ignored", "Excluded", "All", "Sent", "Drafts" and "Scheduled"; click one to show only that category. The gray number after each tab is the number of mails in that category; if some of them are unread, there is also a number on a blue background showing how many are unread (hovering over it shows "Unread mail") |
| Company dropdown | Appears only in "Assigned", "All" and "Sent". The default is "All companies"; pick a company to show only that company's mails |
| Search box | Its placeholder is "Search subject, sender, text". It is not shown in "Drafts" and "Scheduled" |
| **Mark all as read** | Appears only when the current tab has unread mails |
| **Excluded senders N** | Opens the exclusion list; the number is how many entries are in the list. See "Excluding senders" below |
| "… mails" | The total number of mails under the current conditions (including search and company filter) |
| **First fetch** or **Fetch new mail** (with **Stop** on the left while fetching) | See "Fetching mail" above |

![The toolbar of the Mail page](images/guide/ch11-toolbar.png)

The mails in each of the eight category tabs:

| Tab | Mails it contains |
|---|---|
| To assign | Received mails not yet filed under any company, not ignored, whose sender is not excluded, and not archived. This category is shown by default when you open the Mail page |
| Assigned | Mails filed under some company (including the ones you sent) |
| Ignored | Mails you clicked "Ignore" on |
| Excluded | Mails whose sender is on the exclusion list |
| All | Every mail except "Excluded" (including archived, ignored, and the ones you sent) |
| Sent | Mails you sent: those sent from here, and those read in from Gmail's "Sent" when fetching |
| Drafts | Half-written mails and mails that failed to send |
| Scheduled | Mails that have been confirmed and are waiting to be sent (including ones you just clicked send on that are still within the undo time) |

#### Search and filters

- **Search**: Type in the search box; the search starts automatically about 0.3 seconds after you stop typing, with no need to press Enter. It looks in the subject, sender name, sender address, recipients, Cc and body, only within the currently selected category tab. Clear the search box to go back.
- **Filter by company**: Pick a company in the company dropdown (ones with a position are shown as "Company · Position"). If you pick a company in the "All" tab, the page switches to the "Assigned" tab automatically; if you pick a company in the "Sent" tab, it stays in "Sent".
- The selected tab and company are kept in the browser's address bar, so they stay after you refresh the page. The search text is not kept.

![Searching mail in the current tab](images/guide/ch11-search.png)

![Filtering mail by company](images/guide/ch11-company-filter.png)

When no mail matches, one of these lines is shown where the list would be:

| Text shown | Situation |
|---|---|
| "No mail yet. Click “First fetch” to read every mail in the inbox; after that, “Fetch new mail” reads only what arrived since the last fetch." | No mail has been read in at all yet |
| "No mail waiting to be assigned." | Everything in "To assign" has been handled |
| "No mail has been sent from here yet. Click “Compose” to write to a company, or “Reply” / “Forward” in an opened mail." | "Sent" is empty (there is also a **✎ Compose** button below it) |
| "No mail matches" | The search or filter has no results, or this tab is empty |

![What it looks like after To assign is cleared](images/guide/ch11-empty-unassigned.png)

#### A row in the mail list

The list is sorted by mail time from newest to oldest and shows 50 mails at a time. When there are more, there is a **Show more (… left)** at the bottom of the list; each click loads 50 more.

The left side of each row shows the mail information:

- Line 1: the sender name (bold) and the sender address. Unread mails have a blue dot before the name, and their subject is bold too.
- Line 2: the subject. A mail without a subject shows "(no subject)". Mails with attachments have 📎 before the subject; archived mails have an "Archived" mark before the subject (hovering over it shows "Out of the Gmail inbox (archived here or in Gmail)").
- Line 3: a short piece of the start of the body (not shown when the mail is open).
- For mails you sent, line 1 shows a "Sent" mark and "To first recipient"; when there is more than one recipient, "+… more" follows.

The right side of each row shows the mail time and the controls:

| Control | When it appears | What it does |
|---|---|---|
| "Auto" mark | The mail was assigned automatically by the system | Reminds you to check that the assignment is right (hovering over it shows "Assigned automatically from the company name / sender. Please check it; picking a company confirms it") |
| "Assign to company…" dropdown | Mails other than "Excluded" (including ones you sent) | Pick a company to assign this mail to it; for assigned mails it shows the company, and the dropdown is blue |
| **↗** | Assigned mails | Opens the "Mail" tab of this company's details page (hovering over it shows "Open company page") |
| **Ignore** / **Restore** | Received mails not assigned to a company | Moves the mail to "Ignored" / puts it back from "Ignored" into "To assign" |
| **Exclude sender** | Received mails not assigned to a company | See "Excluding senders" below |
| "Excluded" mark and **Take off** | Mails in "Excluded" (no other controls here) | Removes this sender from the exclusion list |

![The marks and controls on a row of the mail list](images/guide/ch11-row.png)

![Show more at the bottom of the list](images/guide/ch11-more.png)

#### Opening a mail

Click a row (anywhere except the controls on the right) to open the mail in place; click again to close it. While opening, it first shows "Loading…", then shows in order:

1. The mail header: "From", "To", "Cc", "Bcc" (the last three only when they have content) and "Date".
2. The body. The body is plain text; web addresses in it can be clicked and open in a new tab. A long body can be scrolled inside the body box. A mail without a body shows "(no text)".
3. The list of attachments (when there are attachments).
4. A row of action buttons:

   | Button | What it does |
   |---|---|
   | **↩ Reply** | Reply to this mail |
   | **↩↩ Reply all** | Reply to everyone involved in this mail |
   | **↪ Forward** | Forward this mail to someone else |
   | **✉ Mark as unread** | Marks the mail as unread again and closes it, with the message "Marked as unread". Mails you sent do not have this button |
   | **🗄 Archive** / **📥 Move to inbox** | After archiving, the message "Archived" appears, the mail no longer shows in "To assign", and an "Archived" mark appears before the subject; click "Move to inbox" to get the message "Moved back to the inbox". Mails you sent do not have this button |
   | **🗑 Delete** | Deletes this mail; see below |

![A mail opened in the list](images/guide/ch11-row-open.png)

#### Unread and read

- Unread mails: a blue dot before the sender and a bold subject; the category tab shows the unread count on a blue background.
- **Opening an unread mail marks it as read automatically.**
- Assigning a mail to a company, taking it out of a company, ignoring it or restoring it also marks it as read at the same time.
- To keep the reminder, open the mail and click **✉ Mark as unread**.
- Clicking **Mark all as read** in the toolbar marks all unread mails in the current list as read: only those in the current category tab, only that company's when a company is selected, and only the search results when there is text in the search box.
  1. First a confirmation box titled "Mark all as read" appears, reading "All unread mails in “(tab name)” will be marked as read (in Gmail too while “Sync with Gmail” is on).". When a company is selected, the tab name is followed by " · company name"; while searching, it reads "All unread mails in “(tab name)” that match “(search text)” will be marked as read (……).".
  2. Click **Mark all as read** in the confirmation box, and "Marked … mails as read" appears. Click "Cancel" and nothing changes.

  ![The confirmation before "Mark all as read"](images/guide/ch11-read-all-confirm.png)

![Marking all mails in the current tab as read](images/guide/ch11-read-all.png)

#### Deleting mail

1. Open the mail and click **🗑 Delete**.
2. A confirmation dialog "Delete mail" appears, saying "The mail moves to the Gmail trash and is removed here (and from its company).". When "Sync with Gmail" is off, it says "The mail is removed only here (and from its company). “Sync with Gmail” is off, so the mail in Gmail is not touched."

   ![The confirmation dialog before deleting a mail](images/guide/ch11-delete-confirm.png)
3. Click **Delete** to confirm, or "Cancel" to give up.
4. After deleting, the message "Deleted; the mail is in the Gmail trash" appears; when "Sync with Gmail" is off, the message is "Removed here (the mail in Gmail is unchanged)".

> [!WARNING]
> After deletion the mail is gone from this app and cannot be restored inside the app. When "Sync with Gmail" is on, it is in the Gmail trash and you can get it back in Gmail; if "Sync with Gmail" is off, the mail is only removed from this app and the original in Gmail is left alone.

#### Viewing and downloading attachments

This app does not store attachment files; it only records their file names and sizes. When you open a mail with attachments, each attachment is listed below the body (📎 file name size).

1. Click the attachment (hovering over it shows "Click to download (read from Gmail)").
2. The size to the right of the attachment changes to "Reading…", and the app connects to Gmail to fetch the file.
3. Once fetched, the browser saves it to your downloads folder.

![Attachments in a mail; click to download](images/guide/ch11-attachment.png)

Downloading needs a connection to Gmail. If the mail has been permanently deleted from Gmail, the message "Gmail no longer has this mail (it may have been deleted)" appears. For mails larger than 8 MB in total, no attachment information is recorded, so no attachment list is shown; please view them in Gmail.

### 11-5. Assigning mail to companies

Once a mail is assigned to a company, it appears in the "Mail" tab of that company's details page, and AI analysis reads it too.

#### Automatic assignment

The app automatically looks for a company for mails that "nobody has decided on yet". Automatically assigned mails have an "Auto" mark and go into "Assigned". It runs at these times: whenever a mail fetch ends (including when it is stopped), after you assign a mail by hand, after you take a sender off the exclusion list, and after you send a mail without specifying a company.

It decides on three levels, checked in this order:

1. **The company name or address matches directly**: the company name appears in the mail's subject or the sender name; the company name appears in the domain of the sender's mail address (only for company names made of plain English letters and digits, e.g. `recruit@sony.co.jp` matches the company name Sony); or the sender's address is written in the "Contact" field of this company's offer. If this level matches only one company, the mail is assigned to it; if it matches several companies at once (for example, a mass mail introducing several companies), it is not assigned automatically, the next two levels are not checked, and the mail stays in "To assign" for you to handle.
2. **The same sender you assigned by hand before**: when the first level matches no company, it checks whether you have ever assigned mail from this address to one company by hand.
3. **A company name appears at the start of the body**: when neither of the first two levels decides, it checks whether the first 2000 characters of the body mention the name of only one company.

Some details:

- When comparing company names, words such as "株式会社", "有限会社", "合同会社", "(株)", "Co., Ltd.", "Corporation", "Inc." and "LLC" are ignored, and full-width/half-width and upper/lower case are not distinguished.
- Company names that are too short do not take part in automatic assignment: Japanese and Chinese names need at least 2 characters, and English names at least 3 letters. An English name only counts when it appears as a whole word (the company name NTT does not match "ntta").
- When the same company has several offers, the mail goes to the most recently updated one.
- Job sites send mail for many companies from the same address, so mails from the domains of OfferBox, TechOffer, マイナビ, リクナビ, ONE CAREER, Wantedly, doda, エン・ジャパン, 外資就活, ビズリーチ and Green are not assigned by "company name in the domain" or "sender you assigned by hand before"; only the company names in the subject, sender name, "Contact" field and body are considered.
- Mails you send from here, and mails read in from Gmail's "Sent", are also assigned automatically by the same rules, based on the first recipient.
- **Mails you have decided on yourself are never changed automatically again**: mails you assigned by hand, took out of a company by hand, or ignored are never touched by automatic assignment.
- Mails from excluded senders do not take part in automatic assignment.

![Automatically assigned mails have an "Auto" mark](images/guide/ch11-auto-assigned.png)

> [!TIP]
> Automatic assignment is only the system's guess. When you see the "Auto" mark, please check that the company is right; if not, pick the right company in the dropdown, and the "Auto" mark disappears after you do.

#### Manual assignment

1. Find the mail in "To assign" on the "Mail" page.

   ![Finding the mail to handle in To assign](images/guide/ch11-unassigned-list.png)
2. Pick a company in the "Assign to company…" dropdown on the right of the row. The dropdown lists all offers, sorted by company name; ones with a position are shown as "Company · Position".

   ![Picking the company to assign to in the dropdown](images/guide/ch11-assign-select.png)
3. The lower right shows "Assigned to “company name”". If this assignment lets other mails from the same sender that are waiting to be assigned find a company too, they are filed along with it, and the message becomes "Assigned to “company name”; … more mails from the same sender followed" (the number counts only mails from the same sender).

   ![The message after a successful assignment](images/guide/ch11-assign-toast.png)
4. The mail leaves "To assign", goes into "Assigned", and is marked as read.

If the company you want is not in the dropdown, you first need to add an offer for that company; see [7-2 Adding by hand](#7-2-adding-by-hand).

#### Moving to another company or out of a company

- **Move to another company**: in "Assigned", change the row's dropdown to another company.
- **Take out of a company**: change the dropdown back to "Assign to company…" at the top. The message "Taken out of the company" appears, and the mail returns to "To assign". Taking it out is your decision, so automatic assignment will not put it back afterwards.

![Taking a mail out of a company](images/guide/ch11-unassign.png)

#### Ignoring and restoring

For mails unrelated to job hunting whose whole sender you do not want to exclude, you can ignore them:

1. In "To assign", click **Ignore** on the row; the message "Ignored" appears, and the mail moves to "Ignored".
2. To get it back, click **Restore** in "Ignored"; the message "Moved back to “To assign”" appears. A restored mail counts again as "nobody has decided on it", so it may be assigned automatically later.

![The Ignored tab; you can restore mails at any time](images/guide/ch11-ignored-tab.png)

#### Excluding senders

For senders of ads, notifications and the like that you never want to see again, you can exclude the whole sender. For an excluded sender, both existing and future mails go into "Excluded"; they do not appear in the other lists and are not assigned automatically. **Mails are not deleted**, and you can undo this at any time.

Excluding from a mail:

1. In "To assign", "Ignored" or "All", click **Exclude sender** on the row of a mail that is not yet assigned to a company.
2. The "Exclude sender" window opens; choose the scope:
   - "Only this address: …": excludes only this one mail address (selected by default).
   - "The whole domain, subdomains included: @…": excludes every address under this domain. This option is not available when the sender uses a public mail provider such as gmail.com, yahoo.co.jp, outlook.com, icloud.com, docomo.ne.jp or qq.com.

   ![Choosing whether to exclude only this address or the whole domain](images/guide/ch11-exclude-dialog.png)
3. Click **Exclude**. The message "Excluded …; … mails moved to “Excluded”" appears (when no mail was moved, it only shows "Excluded …"). Click "Cancel" to do nothing.

Adding or removing directly in the list:

1. Click **Excluded senders N** in the toolbar to open the "Excluded senders" window.
2. Enter a mail address (such as `name@example.com`) or a domain (such as `@example.com`; `example.com` without the @ also works) in the input box, and click **Add**.
3. Each entry in the list is marked "Address" or "Domain"; click **Take off** to remove it, with the message "Took … off the list; … mails restored". When the list is empty, it shows "No sender is excluded yet".

   ![Viewing, adding to and removing from the exclusion list](images/guide/ch11-excluded-list.png)

You can also click **Take off** on the right of a mail in the "Excluded" tab: this removes every list entry (address and domain) that covers this sender.

![Mails in the Excluded tab](images/guide/ch11-excluded-tab.png)

Notes:

- Mails you assigned to a company **by hand** are not affected by exclusion and stay with the company; mails the system assigned **automatically** are taken out of the company when excluded. Mails you sent yourself are not affected either.
- After you take a sender off, its mails return to their original category and take part in automatic assignment again.
- If what you enter is not valid, the message "Enter a mail address (name@example.com) or a domain (@example.com)" appears; if you try to exclude a whole public mail domain, the message "… is a public mail provider and cannot be excluded as a whole. Exclude the specific address instead" appears.

### 11-6. Mail in the offer details

Open a company's offer detail page and click the **Mail** tab to see all mails assigned to this company. The number on the tab is the number of mails. Clicking **↗** on the right of an assigned mail on the "Mail" page also brings you here.

![The Mail tab of the offer detail page](images/guide/ch11-detail-tab.png)

#### Top

- The title "Mail" and the total number of mails; when there are unread mails, "… Unread" is shown on a blue background.
- **Mark all as read**: appears when there are unread mails; marks all of this company's mails as read, with the message "Marked … mails as read".
- **✉ New mail**: write a new mail to this company; you can have AI draft it (see "Replying and drafting with AI" below).

![The top of the Mail tab on the details page](images/guide/ch11-detail-top.png)

When this company has no mail yet, it shows "No mail for this company yet. Assign mails to it on the Mail page" and an **Open Mail page** button.

![What it looks like when the company has no mail yet](images/guide/ch11-detail-empty.png)

If there is a "Drafts & sending" panel below the top, this company has saved drafts, mails waiting to be sent, or mails just sent; see "Scheduled sending and the outbox" below.

#### Timeline

Mails are grouped by date and arranged in a timeline from newest to oldest. Each date has a line (the date and how many days ago it was), followed by that day's mails. Each mail is a card:

- The line above the card: a "Received" (sent by the company) or "Me" (sent by you) mark, and the time of day. Read mails from the company also have a small **Mark as unread** button here.
- The top of the card: the sender's avatar (the first character of the name), the name and the address. Unread mails have a blue **Unread** mark and a blue edge on the left of the card.
- The upper right of the card: a **▾ Show original** button; mails from the company also have an **AI reply** button.

Cards are folded by default and show only the subject and a summary:

- If AI analysis has been run for this company, the summary is a one-sentence summary starting with "✦ AI", followed by the to-dos and schedule items read from this mail; on the right is **Handle in AI analysis ›**, which takes you to the "AI analysis" tab. When you click one of those to-dos or schedule items, if it has a matching sentence in the original text, the card opens, scrolls to that sentence and highlights it; if there is no matching sentence, it takes you to the "AI analysis" tab. For details, see [10-3 AI analysis](#10-3-ai-analysis).
- If there is no AI analysis yet, the summary is the first two lines of the body.

![A folded mail card (with AI analysis)](images/guide/ch11-card-folded.png)

Opening and reading:

1. Click **▾ Show original**, or click the summary part of a folded card, to open the card and show the full text. Click **▴ Hide original** to fold it.

   ![An opened mail card](images/guide/ch11-card-expanded.png)
2. Opening an unread mail, clicking the card, or clicking the "Unread" mark all mark it as read. To mark it as unread again, click **Mark as unread** in the line above the card.

   ![The mark on unread mails, and marking a read mail as unread again](images/guide/ch11-card-unread.png)
3. Mails with attachments list them at the bottom of the card; click to download (the same as in "Viewing and downloading attachments").

> [!NOTE]
> Mails do not have a separate "Parse schedule" button. The schedule items mentioned in a mail are read by AI analysis and shown in the card's summary; confirming them and adding them to your schedule is done in the "AI analysis" tab.

#### Quoted conversations

Replies often carry the earlier conversation (quotes starting with ">", or restatements such as "On … wrote:" and "差出人: …"). The app splits these quotes out of the body:

- When folded, the "▾ Show original" button is followed by "· … quoted messages inside".
- When opened, the card body shows only the part written in this mail itself; the quoted messages hang below the card one by one, each level indented further to the right, with one color per level. Each has a mark such as "Thread 1" or "Thread 2" (hovering over it shows "Split out of the conversation quoted inside a mail"); the ones you wrote also have a "Me" mark, ones whose time cannot be read show "time unknown", and ones whose sender cannot be read show "(unknown sender)".
- If a quoted message has the same content as another mail on the timeline (or another quote already shown), it is not shown again; there is only a line "Same text as the mail of …. Click to see it", and clicking it scrolls to that mail and makes it flash.
- At the bottom of the card are "… quoted messages inside" and a **Show original** button; click it to show the complete original text of this mail without splitting, and click **Hide original** to close it.

![Conversations split out of the quotes](images/guide/ch11-card-thread.png)

#### What you cannot do here

On the details page you cannot move a mail to another company or take it out of a company, and you cannot archive, delete or forward it. For these actions, go to the "Mail" page, choose this company in "Assigned", and do them there.

### 11-7. Replying, forwarding and composing

This section covers the editor on the "Mail" page, which works much like Gmail on the web. To have AI draft for you, see the next section, "Replying and drafting with AI".

#### Opening the editor

| What you want to do | How to open it | Window title |
|---|---|---|
| Write a new mail | Click **✎ Compose** in the toolbar | "New mail" |
| Reply to a mail | Open the mail and click **↩ Reply** | "Reply" |
| Reply to everyone | Open the mail and click **↩↩ Reply all** | "Reply all" |
| Forward a mail | Open the mail and click **↪ Forward** | "Forward" |
| Continue a draft | Click the draft in the "Drafts" tab, or click **Continue** | "Draft", "Reply" or "Forward" |

![The editor for a new mail](images/guide/ch11-compose-new.png)

When it opens, the app has already filled in part of the content for you:

| Type | To | Cc | Subject |
|---|---|---|---|
| Reply | The reply-to address set in the original mail; if none, the sender | Empty | "Re: " added before the original subject (not added again if already there) |
| Reply all | Same as above, plus the other recipients of the original mail | The Cc of the original mail | Same as above |
| Forward | Empty; you fill it in yourself | Empty | "Fwd: " added before the original subject (not added again if already there) |
| Compose | Empty | Empty | Empty |

When you reply or reply all, your own address is removed from the recipients automatically. When you reply to a mail you sent yourself, the recipients are that mail's original recipients.

When the original mail was also sent to people other than the sender, there are two toggle buttons, **↩ Reply** and **↩↩ Reply all**, at the very top of the window; you can switch at any time, and switching only changes To and Cc.

![When replying, the recipient and subject are already filled in](images/guide/ch11-compose-reply.png)

#### Fields in the window

| Field | Description |
|---|---|
| From | Your Gmail address; it cannot be changed. When replying, forwarding or linking a mail, it is shown together with your name. The sender name the other party sees comes from "Sender name" in Settings; if that is empty, the name under "Basic information" on the entry sheet page is used |
| To | See "Entering recipients" below. On the right of this field are two small words, **Cc** and **Bcc**; the matching field appears only after you click them |
| Cc / Bcc | Filled in the same way as To. People in Bcc receive the mail, but the other recipients cannot see them |
| Subject | The mail subject |
| Company | Which company this mail is filed under after it is sent (it is recorded on that company's timeline, and AI analysis reads it too). The default is "None (decide automatically)", meaning it is decided automatically from the recipients and subject after sending. When replying to or forwarding an assigned mail, that company is selected by default |
| Linked mail | Appears only for "Compose"; see "Linked mail" below |
| Body editor | See "Rich text toolbar" below |

#### Entering recipients

- After typing a mail address, press Enter, type a comma or semicolon, or click elsewhere, and the address becomes a small tag. The tag shows the name (or the address when there is no name); hover over it to see the full form.
- As you type, addresses you have exchanged mail with before are suggested below (people who mailed you and people you mailed, up to 8); use the up and down arrow keys to choose, and press Enter or Tab to select, or click with the mouse.
- Click **✕** on a tag to delete it; double-click a tag to edit it again; press Backspace in the empty input area to turn the last tag back into editable text.
- You can paste several addresses at once, separated by commas or semicolons.
- An address with an invalid format is shown as a red tag.

![Recipients are shown as small tags, and addresses you have exchanged mail with are suggested as you type](images/guide/ch11-address-input.png)

![Clicking Cc or Bcc adds the matching field](images/guide/ch11-cc-bcc.png)

#### Linked mail

When composing, you can attach the new mail to the conversation of an existing mail:

1. Pick a mail in the "Linked mail" dropdown. The options are the mails of the company selected in "Company"; when no company is selected, all mails. In both cases only the latest 100 are listed. Each option shows the time, the sender (mails you sent show "Me") and the subject.

   ![Attaching a new mail to the conversation of an existing mail](images/guide/ch11-link-mail.png)
2. After you pick one, the fields among To, Cc, Subject and Company that are **still empty** are filled in as for "reply to this mail", and a quote of that mail appears below the body.
3. When sent, this mail joins that mail's conversation, with its original text attached below the body.

Leave it as "None (a new conversation)" for a completely new mail.

#### Rich text toolbar

Below the body editor is a row of formatting buttons. Select the text first, then click a button:

| Button | Hover text | What it does |
|---|---|---|
| B | "Bold (Ctrl+B)" | Bold |
| I | "Italic (Ctrl+I)" | Italic |
| U | "Underline (Ctrl+U)" | Underline |
| S | "Strikethrough" | Strikethrough |
| "Size" dropdown | "Size" | Choose "Small", "Normal", "Large" or "Huge" |
| A (with a color bar) | "Text color" | Opens the browser's color picker and applies the chosen color to the selected text. The default is red |
| 1. | "Numbered list" | Turns it into a numbered list |
| • | "Bulleted list" | Turns it into a bulleted list |
| ⇤ | "Indent less" | Moves left one level |
| ⇥ | "Indent more" | Indents right one level |
| ❝ | "Quote" | Turns the paragraph into quote style |
| 🔗 | "Insert link" | Shows an input box "Link address (https://…)"; enter an address starting with `http://`, `https://` or `mailto:` and the selected text becomes a link; addresses in other formats do not take effect |
| T̸ | "Remove formatting" | Removes the formatting of the selected text |

![The formatting buttons below the body](images/guide/ch11-editor-bar.png)

#### Signature

If you have filled in "Signature" in the "Gmail" card on the Settings page, a newly opened editor automatically includes "-- " and your signature in the body; you can edit or delete it directly. It is not added again when you reopen a saved draft. For how to set it, see [6-4 Gmail](#6-4-gmail).

![The signature added automatically to a new mail](images/guide/ch11-signature.png)

#### Quoted original mail

When you reply, forward, or link a mail while composing, there is a small **···** button below the body (hovering shows "Show the quoted mail"). Click it to open and view the original mail that will be attached below the body; click again to close it ("Hide the quoted mail").

- This quote is **always sent with the mail**; it cannot be removed or edited.
- When replying, the quote format is a line giving the original mail's time and sender (for an original mail in Japanese, like `2026年12月8日(火) 8:57 名前 <address>:`; in Chinese, like `name <address> 于…写道：`; in English, like `On … wrote:`), followed by the original text with each line starting with ">"; when forwarding, it is a block starting with "---------- Forwarded message ---------", with the original mail's sender, date, subject and recipients (and Cc, if any).

![Viewing the original mail quote that will be sent with the mail](images/guide/ch11-quote.png)

#### Attachments

- Adding: click **📎 Attach files ▾** in the lower left of the window and choose where the files come from in the menu, or drag files straight into the window; while dragging over the window, it shows "Drop files to attach them".
  - **💻 From this computer**: choose files on your computer (you can choose several).
  - **🗂 From company files**: lists the "Files" tab of the company chosen under "Company" (grouped as on the tab). Tick the files you want and click **Attach**. A file already attached shows "Attached"; one that would take the total over 25 MB shows "Too large" and cannot be ticked. This item is greyed out while no company is chosen.
- Added attachments are listed below the body (📎 file name size); click **✕** to remove one. Below them it shows "… attachment(s), … in total".
- A file with the same name and the same size is not added twice.
- All attachments together must not exceed **25 MB**. When they do, red text shows "The attachments add up to …, more than Gmail’s 25 MB limit. Remove some", and neither the "Send" button nor the "▾" next to it can be clicked.
- When forwarding a mail with attachments, there is a checkbox below the body, "Forward the original attachments too: file names…", checked by default. Uncheck it to leave out the original attachments. The original attachments are read from Gmail at the moment of sending; if Gmail no longer has the original mail by then, the forward fails to send.

![Added attachments](images/guide/ch11-attach.png)

![Attachments over 25 MB cannot be sent](images/guide/ch11-attach-too-big.png)

![Forwarding includes the original attachments by default](images/guide/ch11-forward-files.png)

#### Automatic draft saving

- While you write, the content is saved as a draft automatically each time you pause for about 2 seconds. The bottom of the window shows "Saving draft…", then "Draft saved hh:mm". Before anything has been saved, it shows "Ctrl + Enter to send" there.
- When you close the window by clicking **✕** in the upper right, pressing Esc or clicking outside the window, what you wrote is saved as a draft, with the message "Saved as a draft". A window in which nothing was changed leaves no draft when closed.
- Drafts are in the "Drafts" tab, and you can continue writing them at any time.
- Clicking **🗑 Discard** in the lower left (hovering shows "Throw this mail away (its saved draft too)") first opens a confirmation dialog "Discard draft": "Discard it? The saved draft and its attachments are deleted too, and cannot be brought back.". Click **Discard** to throw the mail away and close the window, with the message "Draft discarded", or "Cancel" to go back to the window.

![Drafts are saved automatically, and the bottom shows when](images/guide/ch11-draft-saved.png)

#### Sending

1. The **Send** button can be clicked only when there is at least one recipient (in any of To, Cc or Bcc) and the attachments are within the limit.
2. Click **Send**, or press Ctrl + Enter (Command + Enter on a Mac).
3. Before sending, the app checks the following in order:
   - If an address has an invalid format, the message "“…” is not a valid mail address" appears, and nothing is sent.
   - If the subject is empty, a confirmation dialog "No subject" appears: "This mail has no subject. Send it anyway?". Click **Send anyway** to continue, or "Cancel" to go back and fill it in.

     ![The confirmation dialog when there is no subject](images/guide/ch11-no-subject.png)
   - If the body (outside the signature) contains words such as "附件", "添付" or "attach" but no file has been added, a confirmation dialog "Forgot an attachment?" appears: "The text mentions an attachment, but no file is attached. Send it anyway?". Click **Send anyway** to continue.

     ![The confirmation dialog when the body mentions an attachment but no file is added](images/guide/ch11-forgot-attach.png)
   - A new mail whose subject, body and attachments are all empty cannot be sent, with the message "The mail has no subject, text or attachment, so it cannot be sent".
4. The window closes, and the lower right shows "Queued; it goes out in … s (you can undo until then)", with an **Undo** button in the message.

   ![You can undo for a few seconds after sending](images/guide/ch11-sent-undo.png)
5. If you click **Undo** within the undo time (5 seconds by default), the mail is not sent; the message "Sending undone; it is back in the drafts" appears, and the editor opens again so you can keep editing. If you click too late and the mail has already started to go out, the message "This mail has started to go out; it is too late to undo" appears.
6. Only after the undo time has passed is the mail really sent, and after that it cannot be recalled.

Change the undo time with "Undo send" in the "Gmail" card on the Settings page. You can choose "Off", "Can be undone for 5 s", "Can be undone for 10 s", "Can be undone for 20 s" or "Can be undone for 30 s"; the default is 5 seconds. With "Off", clicking "Send" sends the mail immediately; the message becomes "Queued; it goes out in a moment", with no "Undo" button.

![Changing the undo time on the Settings page](images/guide/ch11-undo-setting.png)

> [!CAUTION]
> When the message "Queued" appears, the mail is actually still waiting out the undo time, and is only really sent in the background after that. If you close the app within those few seconds, the mail is sent the next time you start the app. If the actual sending fails, as long as the app page is still open (on any page), a red message pops up at the bottom right: "The mail “subject” was not sent: reason. It is under “Drafts”; edit it and send it again", and the mail appears in the "Drafts" tab with a red "Failed"; see "When sending fails" below.

#### After sending

- The mail is sent through your Gmail account, and a copy is also in Gmail's own "Sent".
- The mail appears in the "Sent" tab of this app.
- If you chose a "Company", it is filed under that company; if not, it is decided automatically from the recipients and subject. Once it is filed under a company, you can see it in that company's "Mail" tab, a "Mail sent to recipient" entry (for a reply, "Reply mail sent to recipient") is added to the progress log in "Overview", and AI analysis is run again for this company automatically (AI must be configured); see [10-3 AI analysis](#10-3-ai-analysis).
- A reply carries the conversation information, so both the other party's mailbox and your own Gmail show it in the same conversation as the original mail.

![Mails in the Sent tab](images/guide/ch11-sent-tab.png)

### 11-8. Replying and drafting with AI

When you reply to a mail or write a new mail from the offer detail page, a different window is used: you first tell AI what you want to say, AI writes a draft, and you edit and confirm it before it is sent. **Nothing is sent before you confirm.**

Before using it, you need to configure AI ([6-6 AI model](#6-6-ai-model)) and Gmail ([6-4 Gmail](#6-4-gmail)).

#### Entry points

| Entry point | Where | Used for |
|---|---|---|
| **AI reply** | In the "Mail" tab of the details page, in the upper right of every mail card from the company (hovering shows "Say what you want to reply and let AI draft it; it is sent only after you confirm (and can be timed)") | Replying to this mail |
| **✉ New mail** | In the upper right of the "Mail" tab of the details page (hovering shows "Write a mail to this company; AI can draft it") | Writing a new mail to this company on your own initiative |
| **AI reply** or **✦ AI mail** on a to-do | Open a to-do in the "AI analysis" tab of the details page | Replying or writing a mail about this to-do; see [10-3 AI analysis](#10-3-ai-analysis) |

![The two entry points for AI reply and AI mail](images/guide/ch11-ai-entry.png)

#### Step 1: Tell AI what you want to say

Click an entry point to open a window titled "AI reply · company name" ("New mail · company name" for a new mail). The window has:

| Field | When it appears | Description |
|---|---|---|
| "Linked mail (optional)" | For a new mail, when this company already has mail | Pick a mail (the latest 100 of this company's mails are listed), and the new mail is sent as a "reply to it", joining its conversation, with its original text attached below the body. The default is "None, write a new mail" |
| "Linked to-do" | When this company's AI analysis has to-dos not yet confirmed | Pick a to-do and AI writes about that matter; once the mail is confirmed and sent, this to-do is marked as confirmed automatically. The default is "None" |
| "What do you want to reply?" ("What should the mail say?" for a new mail) | Always | Write down your points (for example "Accept; I would like to move it to the afternoon of December 8"). You can write in Chinese, or leave it empty |

![Step 1 of AI reply: writing down the points of your reply](images/guide/ch11-ai-step1.png)

![Step 1 of an AI-written new mail](images/guide/ch11-ai-step1-compose.png)

Then click the button in the lower right (or press Ctrl + Enter in the input box):

- When you have written points or picked a to-do, the button is **Generate reply** (**Generate mail** for a new mail).
- When you have written nothing, the button is **Draft from the conversation** (**Let AI decide and draft** for a new mail), and AI decides by itself from the conversation how to reply, or what is most worth contacting the company about right now.

The button changes to "Drafting…", and after a moment you move on to step 2. Click **Cancel** to close the window.

When drafting, AI refers to:

- This company's recent mails (up to 6, up to and including the one being replied to) and recent site messages (up to 4);
- This company's AI analysis results (overview, to-dos not yet done, things waiting on the company);
- This company's upcoming registered schedule items (up to 5);
- The name, school, faculty/department, phone number and mail address you filled in under "Basic information" on the entry sheet page;
- Your writing habits and the mails you sent yourself in the past (see "AI learning your writing habits" below);
- The points you wrote and the linked to-do.

How AI writes:

- The language matches the company's mail; when the company writes in Japanese, it writes polite Japanese business style for job hunting.
- When replying, it responds only to what the company's mail asked for. When the company announced a date, time, format, or materials to submit, it restates them and confirms.
- It does not make up facts you did not provide. Content that only you can decide and that you did not write (such as which date to choose) is left as the placeholder "〇〇" for you to fill in.
- If "Signature" is filled in in Settings, AI does not write a sign-off, and "-- " and your signature are added at the end of the draft automatically; if no signature is filled in, AI writes a sign-off using the name, school and faculty/department from the entry sheet, and any item not filled in there is written as "〇〇".

#### Step 2: Check and edit the draft

Once the draft is ready, the window widens into two columns: **the mail itself on the left** (the reply / reply-all switch, recipients, subject, body, the quoted mail, attachments and yellow warnings) and **three cards on the right**: AI fine-tuning, the points (which can regenerate the draft), and the send time (with the sending address under it). The right column stays in view while you scroll through a long mail. When the window is narrow (below about 900 pixels), the two columns stack. The items are:

| Field | Description |
|---|---|
| **↩ Reply** / **↩↩ Reply all** toggle | Appears only when the original mail was also sent to other people; switching only changes To and Cc |
| "To" | Filled in automatically; entered the same way as in "Entering recipients" in the previous section. On the right are **Cc** and **Bcc**; the matching field appears only after you click them |
| "Subject" | When replying (or when a mail is linked), it is "Re: original subject"; for a new unlinked mail, AI drafts it |
| "Reply" ("Mail text" for a new mail) | The draft written by AI. It is a plain text box (no formatting buttons), and you can edit it directly |
| **···** quoted original mail | Appears when replying or when a mail is linked; it is sent together with the mail |
| Attachment list | Click **📎 Attach files ▾** in the lower left and choose "💻 From this computer" or "🗂 From company files" (ticked from this company's "Files"), or drag files in; the total size again must not exceed 25 MB |
| "✦ Let AI fine-tune the draft" | See "Letting AI fine-tune" below |
| "Points of the reply (change them and regenerate)" ("Points of the mail (change them and regenerate)" for a new mail) | See "Regenerating" below |
| "Send" | "Now" or "At a set time"; see "Confirming and sending" below |
| "Will be sent from …" | Shows which address the mail will be sent from |

When the content of step 2 is taller than the window, the whole window scrolls with the page, and the buttons ("📎 Attach files ▾", "🗑 Discard", "Confirm and send") stay at the bottom of the window.

![The draft written by AI, which you can edit directly](images/guide/ch11-ai-step2.png)

![Fine-tuning, regenerating and send time below the draft](images/guide/ch11-ai-step2-lower.png)

For a new mail, the recipient is filled in automatically in this order: the contact address recorded in the linked to-do; the reply-to address or sender of the company's latest mail (skipping addresses like no-reply); the address in the offer's "Contact" field; an address appearing in the body of this company's mails. **If none is found, the recipient is empty and you need to fill it in yourself. Always check the recipient before sending.**

Yellow reminders that may appear:

- "The draft still has “〇〇”; fill it in before sending": the body still has a placeholder left by AI. This is only a reminder and does not stop you from sending; be sure to change it yourself.
- "The basic info of your entry sheet has no … yet, so the signature has “〇〇”. Fill it in, then regenerate from the points.": the ellipsis lists the items not filled in (name, school, faculty/department). The **Fill it in ↗** after it opens the entry sheet page in a new tab. This reminder does not appear when "Signature" is filled in in Settings.

![The reminder when the draft has placeholders left](images/guide/ch11-ai-warnings.png)

#### Letting AI fine-tune

In the "✦ Let AI fine-tune the draft" box:

- Click a preset button to edit directly:

  | Preset | Effect |
  |---|---|
  | **More concise** | Shorter without losing information |
  | **More polite** | More polite and humble wording, with more fitting keigo (honorific language) |
  | **More natural Japanese** | Turns it into more natural Japanese job-hunting business writing, fixing unnatural or wrong keigo |
  | **Confirm the schedule** | Restates and confirms the date, time, place or format, and what to prepare that the company mentioned |
  | **Add thanks** | Adds a sentence of thanks in a suitable place |

- Or write a specific request in the input box (for example "make the second paragraph softer" or "change the date to December 9"), and click **Apply** (or press Ctrl + Enter). The button changes to "Changing…", and the body box cannot be edited while it is being changed.
- **Changing only part of it**: first select a passage with the mouse in the body box above; the fine-tune box then shows "Only the selected part: “…”", and AI rewrites only this passage, leaving the rest untouched word for word. Click **Whole draft instead** after it to cancel the selection.

  ![After selecting a passage, let AI change only that passage](images/guide/ch11-ai-tune-selection.png)
- When the change is done, the message "The draft was changed as asked" or "The selected part was changed" appears.
- AI edits on top of the current draft (including what you changed by hand), and changes only what the request covers.
- After each AI change, **↶ Undo AI change** appears above the body box; each click goes back one step, and you can go back several times in a row.

  ![You can undo after AI has made changes](images/guide/ch11-ai-undo.png)

#### Regenerating

To rewrite in a different direction, change the points in "Points of the reply (change them and regenerate)" and click **Regenerate from the points** (the button changes to "Generating…"). AI rewrites the whole body according to the new points, keeping the recipient and subject unchanged. The version before the rewrite can also be brought back with "↶ Undo AI change".

#### Drafts are saved automatically

Once the AI has written a draft (step 2), the reply is saved as a draft by itself: about 2 seconds after you stop typing, the bottom of the window shows "Saving draft…" and then "Draft saved HH:MM". There is no separate save button. What is saved includes the body, recipients, subject, attachments, points and linked to-do. Later, click **Continue editing** in the "Drafts & sending" panel of this company's "Mail" tab to continue writing (it starts directly from step 2).

#### Confirming and sending

1. In "Send", choose:
   - **Now** (the default);
   - **At a set time**: a date and time appear on the right, defaulting to tomorrow 09:00. The date cannot be before today; when the time is not later than now, "The time has to be later than now" is shown and the button cannot be clicked.

   ![Choosing scheduled sending in the AI window](images/guide/ch11-ai-send-later.png)
2. Click **Confirm and send** in the lower right (**Confirm and schedule** when scheduling). The button changes to "Submitting…".
   - All of these must be met, or the button is grayed out: the body is not empty, there is at least one recipient, the subject is not empty, and the attachments do not exceed 25 MB.
   - If an address has an invalid format, the message "“…” is not a valid mail address" appears and nothing is submitted.
3. The window closes:
   - When sending now, the message "Queued; it goes out in … s (you can undo until then)" appears with an **Undo** button; if you click it within the undo time, the message "Sending undone; it is back in the drafts" appears, and the mail becomes a draft again and stays in the "Drafts & sending" panel. When "Undo send" is set to "Off", the message is "Queued; it goes out in a moment", with no "Undo" button.
   - When scheduling, the message "Scheduled for …" appears.

   ![After confirming, you can still undo within the undo time](images/guide/ch11-ai-queued.png)
4. If a to-do is linked, it is marked as confirmed only after the mail (or message) has actually gone out. If you undo the sending, put it back into the drafts, or the sending fails, the to-do stays unchanged.
5. Afterwards, you can see its status in the "Drafts & sending" panel. As long as you stay on this tab, the lower right shows "Sent" when it actually goes out; on failure it shows "Not sent: reason". When a mail fails to send, a red message also pops up even if you have left this tab (with the app page still open): "The mail “subject” was not sent: reason. It is under “Drafts”; edit it and send it again".

#### Closing the window

- **Step 2 (there is a draft)**: clicking "✕" in the upper right, pressing Esc, or clicking outside the window saves the latest content first and then closes, with the message "Saved as a draft". If you do not want the reply, click **🗑 Discard** in the lower left and then **Discard** in the confirmation dialog; the saved draft is deleted too, and "Draft discarded" appears.
- **Step 1 (no draft yet)**: if you have written points, closing brings up a confirmation dialog "Discard draft": "This reply has not been sent, and closing will lose your edits. Discard it?". Click **Discard** to close and throw it away, or "Cancel" to go back to the window.

![The confirmation dialog when closing step 1 with points written](images/guide/ch11-ai-discard.png)

### 11-9. Scheduled sending and the outbox

All mails that have been confirmed but not yet sent, saved drafts, and mails that failed to send can be seen in two places: the "Drafts" and "Scheduled" tabs on the "Mail" page (mails of all companies), and the "Drafts & sending" panel on each company's details page (only that company's).

#### Scheduling in the Mail page editor

1. When the mail is ready, click the **▾** to the right of the **Send** button (hovering shows "Schedule send").
2. The menu that opens has:

   | Option | Send time |
   |---|---|
   | "Tomorrow morning" | Tomorrow 8:00 |
   | "Tomorrow afternoon" | Tomorrow 13:00 |
   | "Monday morning" | Next Monday 8:00 (if today is Monday, the Monday of next week) |
   | "📅 Pick date and time" | You choose |

   Each preset shows the exact date and time on its right.

   ![The scheduled sending menu next to "Send"](images/guide/ch11-send-later-menu.png)
3. Click a preset to schedule directly. Click "📅 Pick date and time" to get date and time inputs (defaulting to tomorrow 09:00; the date cannot be earlier than today), choose, then click **Schedule send**; when the time is not later than now, "The time has to be later than now" is shown and the button cannot be clicked. Click "Cancel" to go back to the preset list.

   ![Choosing the send date and time yourself](images/guide/ch11-send-later-custom.png)
4. Before scheduling, the same checks are done for address format, missing subject and forgotten attachments.
5. The window closes, with the message "Will be sent …; you can change it or take it back to the drafts under “Scheduled”".

For scheduling in the AI reply window, see "Confirming and sending" in the previous section.

#### When scheduled mail goes out

- The app checks about every 15 seconds and sends the mail when the time comes.
- **Mail is sent only while the app is running.** If the app is not open when the time comes, the mail is sent right away the next time you start the app, which may be much later. For important mails, make sure the app is open and the computer is not asleep at that time.
- Scheduled mails have no few-second "Undo" wait; they are sent as soon as the time comes. You can put them back into the drafts before then. (If the scheduled time is less than 45 seconds from now, it is treated as "Now".)
- The send time is based on your computer's local time.

#### The Scheduled tab on the Mail page

Lists all mails waiting to be sent, with the earliest to be sent first. Each row shows: the status ("Waiting" or "Sending"), recipients, company, 📎 number of attachments, subject, start of the body, and the "Sends …" time. Mails you just clicked "Send" on that are still within the undo time also appear here briefly.

![Mails waiting to be sent in the Scheduled tab](images/guide/ch11-scheduled-tab.png)

Each mail waiting to be sent has three buttons on its right:

- Click **Send now** to send it right away instead of waiting for its time.
- Click **Edit** to put the mail back into drafts and open it in the editor at once; after editing, send or schedule it again.
- Click **Back to drafts** (hovering shows "Do not send it now; it goes back to the drafts as written, to be changed and sent later"), and the mail is not sent but becomes a draft again, with the message "Not sent; the mail is back in the drafts". You can then continue editing it in the "Drafts" tab and schedule it again.
- A mail being sent shows "Sending…", and at that point it can no longer be put back into the drafts.
- When there are no scheduled mails, it shows "No mail is waiting to be sent."
- As long as any mail is waiting to be sent, the "Mail" page refreshes automatically every 5 seconds, and mails move to "Sent" automatically once they have gone out.

#### The Drafts tab on the Mail page

Lists all drafts and mails that failed to send, with the most recently saved first. Each row shows: the status ("Draft" or a red "Failed"), recipients ("(no receiver yet)" when empty), company, 📎 number of attachments, subject ("(no subject)" when empty), start of the body, and save time; failed mails also show the reason in red text.

| Button | What it does |
|---|---|
| **Continue** (or just click the row) | Reopens it in the editor |
| **Send again** | Only for mails that failed to send. Sends it again immediately as it is |
| **Discard** | Deletes this draft. A confirmation box "Delete draft" appears first: "This draft (and its attachments) will be deleted and cannot be restored. Delete it?"; click **Discard** to delete it, and the message "Draft discarded" appears |

![Drafts and mails that failed to send in the Drafts tab](images/guide/ch11-drafts-tab.png)

When there are no drafts, it shows "No drafts. A mail closed before it was sent is kept here by itself."

Mail drafts saved from the AI reply window on the details page also appear here. Clicking "Continue" here opens the editor of the "Mail" page (without AI fine-tuning); to keep editing with AI, open it from the "Drafts & sending" panel on that company's details page.

#### The Drafts & sending panel in the details page

When this company has drafts, mails waiting to be sent, being sent, failed, or sent within the last 24 hours, a "Drafts & sending" panel appears at the top of the "Mail" tab; the number after the title is the number of entries. Entries are ordered by time, newest at the top. Each shows the status, the recipient ("→ address", plus "· Cc …" when there is Cc, plus "· 📎 count" when there are attachments), the subject, and the first three lines of the body; when the body is long, there is **Show all** / **Show less**.

| Status shown | Meaning | Buttons you can click |
|---|---|---|
| "Draft · time" | A saved draft | **Continue editing**: reopen it; **Delete**: delete the draft (a confirmation box "Delete draft" appears first: "This draft (and its attachments) will be deleted and cannot be restored. Delete it?") |
| "Waiting · time" | A scheduled mail whose time has not come yet | **Send now**: sends it right away; **Edit**: puts it back into drafts and opens it; **Back to drafts** (hovering shows "Do not send it now; it goes back to the drafts as written, to be changed and sent later"): puts it back into drafts, content kept, with the message "Not sent; the mail is back in the drafts". To delete it, first click Back to drafts, then Delete on the draft |
| "Sending soon" | The time has come or it is waiting out the undo time; it is about to be sent | Same as above |
| "Sending…" | Being sent | No buttons; cannot be cancelled |
| "Sent time" | Sent. It stays in the panel for 24 hours after sending | **Clear**: remove this entry from the panel (does not affect the sent mail). A confirmation box "Clear from the list" appears first: "This entry will be cleared from the list and cannot be restored. One already sent is not taken back; one that failed is deleted with its text. Clear it?" |
| "Failed" | Not sent; the red text below gives the reason | **Edit**: open it to change it; **Send again**: resend immediately as it is; **Clear**: delete this unsent mail (the "Clear from the list" confirmation box also appears first) |

![The Drafts & sending panel on the details page](images/guide/ch11-outbox-panel.png)

When you click "Continue editing" or "Edit": a mail written in the AI window on the details page reopens at step 2 of the AI window; a mail written in the editor on the "Mail" page reopens in that editor.

As long as the panel has mails waiting to be sent or being sent, it refreshes automatically every 5 seconds.

#### When sending fails

Mails that failed to send are **not retried automatically**; they stay in the "Drafts" tab and the "Drafts & sending" panel until you deal with them. At the moment of failure, a red message pops up in the lower right (for about 8 seconds):

- For mail you sent, scheduled, sent again or sent now since you opened the app page this time, the message "The mail “subject” was not sent: reason. It is under “Drafts”; edit it and send it again" appears on any page.
- While this company's "Mail" tab is open, failures found by the "Drafts & sending" panel are also reported (as "Not sent: reason" when there is no subject). Each mail is reported only once.
- For mail that was already scheduled before you reloaded or reopened the page, no message pops up on the "Mail" page; check the "Drafts" tab.

Common reasons:

| Reason shown | What to do |
|---|---|
| "Could not log in to Gmail: check the address and the app password…" | Fix it on the Settings page, click "Test connection", then come back and click "Send again" |
| "Sending the mail failed: …" | Usually a network problem; check your network, then click "Send again" |
| "The app was closed while this was being sent, so it may or may not have gone out. Check your mailbox or the site before deciding to send it again" | The app was closed halfway through sending, and the mail is marked as failed the next time the app starts. First check Gmail's "Sent" to see whether the mail went out; if not, click "Send again"; if it did, click "Clear" or "Discard" |
| "The attached files of this mail are missing, so it was not sent. Open it and attach them again: …" | Click "Edit" or "Continue editing", add the attachments again, then send |
| "Gmail no longer has this mail (it may have been deleted)" | The original attachments to be forwarded can no longer be read. Open the draft, uncheck "Forward the original attachments too", then send |
| "Gmail is not set up yet. Enter the address and an app password in Settings first" | Fill them in on the Settings page |

![A mail that failed to send and the reason](images/guide/ch11-send-failed.png)

After you click "Send again", the mail is sent immediately, with no undo time.

### 11-10. Replying to messages on job sites

Messages that companies send you on OfferBox and TechOffer can also be answered with the same AI window. To reply, the app operates Chrome, typing into the site's chat page and clicking send for you.

Requirement: this company's offer was synced from OfferBox or TechOffer. The "Messages" tab of other offers has no "New message" button; if you try through another entry point, the message "This company was not synced from OfferBox / TechOffer, so there is no chat to send a message to" appears.

#### Steps

1. Open this company's offer detail page and click the **Messages** tab.

   ![The two entry points for sending messages in the Messages tab](images/guide/ch11-msg-tab.png)
2. To reply to a message: click **AI reply** in the upper right of the message card (only messages from the company have it). To send a new message on your own: click **✎ New message** in the upper right (hovering shows "Contact this company through the job site’s messages; AI can draft it").
3. The window that opens works the same as the AI mail reply window (titled "AI reply · company name" or "New message · company name"): write points or leave it empty → generate → edit, fine-tune, regenerate → choose "Now" or "At a set time" → **Confirm and send**. For a new message, the question in step 1 is "What should the message say?", and the button is **Generate message** or **Let AI decide and draft**.

   ![The draft window for a site message, with no recipient or subject](images/guide/ch11-msg-step2.png)
4. After sending, the message appears right away in the timeline of the "Messages" tab (with the sender shown as "Me"), a "Reply message sent" or "Site message sent" entry is added to the progress log in "Overview", and AI analysis is run again automatically.

How it differs from mail:

- There are no recipient, subject, attachment or quote fields; there is only the body (called "Reply" when replying and "Message" for a new message) and "Points of the message (change them and regenerate)" (still "Points of the reply (change them and regenerate)" when replying). As long as the body is not empty, "Confirm and send" can be clicked.
- The bottom of the window shows "Will be sent as an OfferBox (or TechOffer) message to company name".
- AI writes in the short format of site messages: one greeting line at the start, the body, and one closing line, with no long sign-off; only your name is used.
- The "Messages" tab also has a "Drafts & sending" panel, used the same way as for mail (the recipient position shows "Site message").

#### Sending and logging in

- When sending, the app starts the Chrome used for syncing. If this site's account and password are saved in Settings, Chrome runs in the background and logs in automatically, with no visible window; if they are not saved, a Chrome window opens: if the login is still valid it continues automatically, otherwise you need to log in by hand in it (it waits up to 15 minutes), and it continues automatically after you log in. Chrome closes automatically when sending is done.
- **To send messages at a set time, you must first save this site's account and password in Settings**; otherwise, confirming shows "To send a message at a set time, enter the … account and password in Settings first (it runs in the background, nobody can log in by hand)". For how to set it, see [6-3 Job sites](#6-3-job-sites).
- If this site is being synced, the message waits and is sent automatically once the sync ends.
- One send waits at most 20 minutes (including the time waiting for you to log in by hand).
- Messages sent now also have the undo time; like mail, they are sent only while the app is running.

#### When sending fails

Site messages that fail to send are not retried automatically either; the "Drafts & sending" panel shows "Failed" and the reason:

| Reason shown | What to do |
|---|---|
| "The message box or send button was not found on the … chat page, so nothing was sent. A screenshot of the page is saved in the data folder" | The message was not sent. The site's pages may have changed, or the chat for this offer may have been closed. Reply on the site directly |
| "… rejected the message (…)" | The message was not sent. Check the reason on the site |
| "Could not confirm that … took the message; it may have gone out. Check the site before deciding to send it again" | **First check on the site whether the message went out**; only if it did not, click "Send again", so it is not sent twice |
| "The app was closed while this was being sent, so it may or may not have gone out. Check your mailbox or the site before deciding to send it again" | Same as above |
| "Auto login to … did not work. Check the account in the settings" | Fix the account and password on the Settings page, then click "Send again" |
| "Login not completed (window closed or timed out)" | The Chrome window that opened was closed, or you did not log in within the time limit. Click "Send again" and log in once more |
| "The sync process exited unexpectedly. See … for details" | Look at `backend/data/offerbox_reply.log` or `backend/data/techoffer_reply.log` |

When an error happens on the chat page during sending (the first three cases in the table above, among others), the app saves a screenshot of the page at that moment as `backend/data/offerbox_reply_failed.png` or `backend/data/techoffer_reply_failed.png`; each failure overwrites the previous screenshot. The run log of each send is saved in `offerbox_reply.log` or `techoffer_reply.log` in the same folder.

![The panel when a site message fails to send](images/guide/ch11-msg-failed.png)

> [!NOTE]
> Accepting or declining an offer (「承認」 and 「辞退」 on the site) is a separate feature; see [9-9 Accepting or declining an offer on the job site](#9-9-accepting-or-declining-an-offer-on-the-job-site).

### 11-11. AI learning your writing habits

AI summarizes your writing habits from what you actually sent (form of address, opening greeting, level of keigo, length, closing, sign-off, date format, common phrases, and so on), and follows them when drafting and fine-tuning from then on.

#### Where it learns from

| Material | Description |
|---|---|
| The difference between the AI draft and the version you finally sent | For mails and site messages sent through the AI window: what AI first wrote, what you asked AI to change, and what was finally sent. What you deleted, added or replaced shows your habits. Each learning run reads the latest 12 sets |
| Mails you sent yourself | Those read in from Gmail's "Sent" when fetching mail, and mails sent from this app. Each learning run reads the latest 12, without quotes and signatures |
| Site messages you sent yourself | The latest 8 |

#### What it learns

The result of learning is up to 15 rules, one per line, for example "Start with 『お世話になっております。〇〇大学の〇〇です。』" or "Write dates as 『12月18日（金）』". The explanation part of the rules is written in the "AI output language" from Settings, and the quoted original wording is kept as is. The rules record only how you write, not specific facts about any company, nor contact details such as phone numbers or mail addresses.

Besides the rules, each time it drafts, AI also sees the 2 mails (or 2 site messages, preferring ones sent to the same company) you most recently sent yourself, as a reference for tone.

#### Viewing, editing and resetting

It is in the "AI writing habits" text box in the "Gmail" card on the Settings page; for the exact location, see [6-4 Gmail](#6-4-gmail).

![AI writing habits on the Settings page](images/guide/ch11-style-settings.png)

- **View**: the text box holds all the current rules.
- **Edit**: change, add or delete directly in the text box, one rule per line; click outside the box to save (the message "Saved" appears). The next learning run keeps the entries you changed or added by hand, unless new material clearly contradicts them.
- **Reset**: empty the text box. Once it is empty, AI no longer applies rules when drafting; if "Learn automatically" is on, it summarizes again later when the conditions are met.
- When the text box has content, these rules are used for every AI draft and fine-tune from then on.

#### When it learns

- The "Learn automatically" switch is "On" by default. When it is on, after every mail fetch ends, and after every mail or message sent through the AI window, the app checks whether learning is needed, and learns once in the background if any of these conditions is met:
  - There are no rules yet, and there is at least 1 mail or message sent through the AI window, or at least 3 mails you sent;
  - 3 more have been sent through the AI window since the last learning run.
- To learn right away: click **Learn now**; the button changes to "Learning…", and when it is done, the message "Writing habits updated" appears.
- After you set "Learn automatically" to "Off", learning happens only when you click "Learn now"; existing rules keep applying.
- Each learning run calls AI once, so AI must be configured.
- When learning does not succeed, red text below the text box shows "The last learning run failed: reason", for example "Nothing to learn from yet: fetch mail once (Gmail’s Sent folder is read too), or send a few AI replies" or "The AI found no habits to note. Please try again later".

![The message when learning did not succeed](images/guide/ch11-style-failed.png)

> [!NOTE]
> When learning, the text of the mails and messages you sent is sent to the AI service you chose in Settings. If you do not want this, set "Learn automatically" to "Off" and do not click "Learn now".

### 11-12. Things to keep in mind

> [!CAUTION]
> **Sending is real and cannot be recalled.** "Send" and "Confirm and send" really send the mail from your Gmail to the other party; "Confirm and send" on a site message really sends it on OfferBox / TechOffer. Your only chances to change your mind are the undo time after sending (5 seconds by default, which you can raise to up to 30 seconds in Settings) and "Back to drafts" before a scheduled mail's time comes.

- **Always read an AI draft yourself before sending.** AI may get dates, company names or keigo wrong, and may leave "〇〇" placeholders. "The draft still has “〇〇”" is only a reminder and does not stop sending.
- **Check the recipient before sending.** The recipient that AI fills in for a new mail is guessed from the mail exchange; it may not be the person you want to contact, or it may be empty. Replies to mails from addresses like no-reply never reach anyone.
- **Scheduled sending works only while the app is running.** If the app is not open when the time comes, the mail is sent only the next time you start the app.
- **Failed sends are not retried automatically.** When mail you sent or scheduled since you opened the page this time fails, a red message pops up in the lower right; if the page has been closed or reloaded you may not see it, so watch the number on the "Drafts" tab and the red "Failed" in it, as well as the "Drafts & sending" panel on the details page. When the message says it may or may not have gone out, check Gmail or the site first before deciding whether to send again, to avoid sending twice.
- **"Queued" does not mean it has gone out.** This message appears the moment you click "Send"; the actual sending happens after the undo time.
- **"Delete" touches Gmail.** When "Sync with Gmail" is on (the default), mails deleted here go into the Gmail trash, and read and archived states are synced to Gmail too. When you only want to take a mail away from a company, use "take out of a company" or "Ignore", not "Delete".
- "Discard" in the lower left of the editor, "Discard" in the "Drafts" tab, and "Delete" and "Clear" in the "Drafts & sending" panel all open a confirmation dialog first; **what they delete after you confirm cannot be restored**.
- **Only the inbox and "Sent" are read.** Old archived mails, spam, and mails under other labels that are not in the inbox are not read in.
- **Attachments are not stored on your computer.** Downloading an attachment needs an internet connection to Gmail; once the original mail is permanently deleted from Gmail, the attachment can no longer be downloaded. Attachments of drafts and scheduled mails not yet sent are stored in `backend/data/outbox_files/` (in `outbox_files/` in the database's folder if you set the database location with the environment variable `OFFER_DB`), and are cleared once sent or deleted.
- **Long mails are cut off.** Only the first 20000 characters of each mail's body are stored; mails over 8 MB have no body. To see the full content, go to Gmail.
- **Mail content is stored on your computer.** Mails read in and drafts are all stored in the database in `backend/data/`; for notes on backup and privacy, see [16-1 Where the data is stored](#16-1-where-the-data-is-stored).
- **When you use AI, content is sent to the AI service.** AI reply, AI analysis and learning your writing habits all send the text of the related mails and messages to the AI service you chose.
- **Changes to the job sites may make sending messages fail.** Sending site messages depends on the structure of the site's pages; when it fails, reply on the site directly.

---

## 12. Calendar and reminders

The Calendar page puts the schedules of every company (interviews, info sessions, deadlines and so on), the reply deadlines of offers and the submission deadlines of ES (entry sheets) on one calendar. You can also add, edit and delete schedules directly here. While the app is open, a reminder pops up in the lower-right corner of the page when a schedule's reminder time comes; once you connect Google Calendar or Apple Calendar (iCloud), your schedules also sync both ways with the calendar apps on your phone and computer.

### 12-1. Opening the calendar and the page layout

1. Click **Calendar** in the left menu.

   ![Calendar in the left menu](images/guide/ch12-nav-calendar.png)

2. The page is split into a left part and a right part:
   - On the left is the calendar itself (month view or week view).
   - On the right, the top card shows "one day" (its title is the date and weekday, such as December 10 with the weekday), and the card below it is "Next 7 days".

   ![Overall layout of the Calendar page](images/guide/ch12-page-overview.png)

> [!NOTE]
> When the browser window is fairly narrow, the two cards on the right move below the calendar. When the window is very narrow (phone width), the schedules in the month view cells appear only as short colored bars with no text, and "n more" is not shown either. Click the day and look at it in the "one day" card instead.

#### The number in the left menu

Sometimes an orange-yellow number appears to the right of "Calendar" in the left menu. It is **the number of today's schedules that have not been marked as done**: schedules that start today, plus multi-day schedules that started earlier and are still going on today (schedules that already took place today still count until you mark them as done). It is not shown when there are no such schedules today. Schedules of companies whose status is "Declined", "Rejected" or "Closed" are not counted. The number refreshes about once a minute.

#### Buttons above the calendar

| Button / text | What it does |
|---|---|
| "Month" / "Week" | Switches between the month view and the week view. The one currently selected is highlighted. |
| "‹ Prev month" / "Next month ›" | In the month view, goes to the previous / next month. |
| "‹ Prev week" / "Next week ›" | In the week view, goes to the previous / next week (the same buttons; their text changes with the view). |
| "Today" | Goes back to the month (or week) that contains today and selects today. |
| Year and month / date range | The large text to the right of the buttons. The month view shows the year and month (such as December 2026); the week view shows the date range of the week from Monday to Sunday. |
| "🔔 Enable desktop notifications" | Left of "+ Add schedule". Click it to have the browser ask whether to allow this app to send desktop notifications; see [Turning on desktop notifications](#12-4-reminders-and-desktop-notifications). When already allowed, it shows "🔔 Desktop notifications on"; when blocked by the browser, "🔔 Notifications are blocked by the browser; allow them in the site settings"; when the browser does not support them, "🔔 This browser does not support desktop notifications". |
| "+ Add schedule" | The blue button in the upper-right corner. Opens the "Add schedule" window. |

![Buttons above the calendar](images/guide/ch12-toolbar.png)

> [!TIP]
> The app remembers whether you last used the month view or the week view (saved in the current browser) and opens the Calendar page in that view next time. The first time, it opens in the month view.

#### Schedule types and colors

Every schedule on the calendar is marked with the color of its type. There are 8 types:

| Type | Color | Usually used for |
|---|---|---|
| "Interview" | Orange | Interviews, selection interviews |
| "Casual talk" | Sky blue | Casual talks (カジュアル面談), roundtable talks |
| "Info session" | Purple | Company info sessions, seminars (セミナー) |
| "Test" | Teal | Written tests, web tests, coding tests |
| "Aptitude test" | Pink | Aptitude tests, SPI, Tamatebako and the like |
| "Internship" | Green | Internships (インターン) |
| "Deadline" | Red | All kinds of deadlines: document submission, replies, applications and so on |
| "Other" | Gray | Anything that does not fit the types above |

Besides schedules, the calendar also shows two kinds of **deadline markers**. They are not schedules; they start with a small flag "⚑" and are drawn with a red dashed border:

| Marker | Where it comes from | When it is shown |
|---|---|---|
| "Reply deadline" | The reply deadline entered on an offer [9-5 Overview tab](#9-5-overview-tab) | Only while the offer's status is "Reviewing", "In selection", "On hold" or "Offered". |
| "ES deadline" | The "Deadline" entered on a company-specific ES version [14-9 The company version editor](#14-9-the-company-version-editor) | Only while that version's status is still "Draft" (regardless of the offer's status). |

![Colors of the different schedule types, and the flagged deadline markers](images/guide/ch12-types-and-deadlines.png)

> [!NOTE]
> - The offer's "Next action / Action date" is **not** shown on the calendar.
> - Once an offer's status becomes "Declined", "Rejected" or "Closed", that company's schedules disappear from the Calendar page and from the reminders (the schedules themselves are not deleted; you can still see them on the "Schedule" tab of that company's offer detail page). For offers whose status is "Accepted", the schedules are shown as usual.

#### Month view

The month view is a table of 6 rows × 7 columns. Each week starts on Monday, and the date numbers of weekends are lighter.

- **Today**: the date number is shown in a blue circle.
- **The selected day**: the cell has a blue border, and the "one day" card on the right shows this day.
- **Dates outside this month** (the end of the previous month, the start of the next month): the cells are paler. Clicking one goes to that month and selects that day.
- **What is in a cell**: each cell shows at most 3 items. Deadline markers and all-day schedules come first, and the rest are ordered by start time from earliest to latest.
  - A regular schedule is shown as "start time + company name" (such as 14:00 ABC Corp.); all-day schedules and deadline schedules show no time, only the company name.
  - A schedule spanning several days appears on every day it covers; from the second day on, the start time is no longer shown, only the company name, and it is listed together with the all-day schedules.
  - A deadline marker is shown as "⚑ company name" (an ES that no longer has a matching company shows "ES name · version name").
  - Schedules marked as done are paler and struck through.
  - When there are more than 3 items, "n more" is shown below them.
- **Hovering over an item**: the full content pops up. For a schedule it is "company · title"; for a deadline marker it is "Reply deadline · company" or "ES deadline · company".

![Month view](images/guide/ch12-month-view.png)

What you can do in the month view:

1. **Click a day's cell**: selects that day, and the card on the right shows everything on that day.

   ![After clicking a day, the card on the right shows that day's content](images/guide/ch12-month-pick-day.png)

2. **Double-click a day's cell**: opens the "Add schedule" window with the start date already set to that day.

   ![The "Add schedule" window opened by double-clicking a cell](images/guide/ch12-month-dblclick.png)

> [!NOTE]
> In the month view, clicking a schedule inside a cell does the same as clicking the cell (it selects the day); it does not open the edit window directly. To edit, click the schedule's "✎" in the card on the right.

#### Week view

Like a paper planner, the week view shows the 7 days from Monday to Sunday along a 24-hour timeline.

- **The top row**: the weekday and date. Today's date is in a blue circle, and the selected day has a blue ring. Click a day to select it.
- **The "All day" row**: shows all-day schedules, deadline schedules (company name only) and deadline markers ("⚑ company name"). An all-day schedule lasting several days appears on every day it covers.
  - Click a **schedule** there: opens the "Edit schedule" window directly.
  - Click a **deadline marker** there: selects that day (you can click it in the card on the right to jump to it).
- **The timeline**: the hour marks are on the left. Each schedule with a specific time is a colored block, showing "time", "company name" and "title" from top to bottom.
  - The length of the block is the length of the schedule. A schedule without an end time is shown as 30 minutes long; blocks shorter than 45 minutes show only the time and the company name.
  - When several schedules share the same time slot, they are shown side by side.
  - A schedule that crosses midnight is shown as one piece on each of the two days.
  - Schedules that have ended are paler; schedules marked as done are paler and struck through.
  - Hovering over a block pops up "time company · title".
- **The red line**: the red line in today's column (with a red dot at its left end) marks the current time and moves once a minute.
- **Collapsed time ranges**: so that the week fits on one screen, any range of 2 hours or more with no schedules at all during the week collapses into a thin striped band labeled with the time range (such as 00:00 – 09:00). 09:00 to 18:00 is always expanded. When you hover over the band, the stripes turn into a solid highlight, and if you stay a moment the browser's own small tooltip "Show these hours" appears. Click the band to expand it; it collapses again when you move to another week.

![Week view](images/guide/ch12-week-view.png)

![A collapsed time range; click it to expand](images/guide/ch12-week-band.png)

What you can do in the week view:

1. **Click an empty spot on the timeline**: selects that day.
2. **Double-click an empty spot on the timeline**: opens the "Add schedule" window with the start date and time already set to where you double-clicked (rounded to the half hour; for example, double-clicking near 14:40 fills in 14:30).

   ![The "Add schedule" window opened by double-clicking an empty spot in the week view](images/guide/ch12-week-dblclick.png)

3. **Click a block**: opens the "Edit schedule" window for that schedule.

   ![Clicking a block opens the "Edit schedule" window](images/guide/ch12-week-click-block.png)

### 12-2. Viewing a day and a schedule

#### The "one day" card

The card in the upper right shows everything on **the selected day**. Its title is the date and weekday of that day, and to the right of the title is a **+** button (adds a schedule on this day).

- When you have just opened the Calendar page and have not clicked any date yet, the card shows **today**.
- If there is nothing left to do today (nothing at all is planned today, or all of today's schedules have ended or been marked as done, and there is no deadline marker today), the card automatically shows **tomorrow** instead.
- Once you click a day, the card keeps showing the day you clicked until you click another date or click **Today**.
- A schedule spanning several days appears in the card of every day it covers.
- When there is nothing on the day, it shows "Nothing planned on this day".

![The "one day" card](images/guide/ch12-day-card.png)

![The card when nothing is planned on the day](images/guide/ch12-day-card-empty.png)

Each **schedule** in the card shows the following:

| Position | Content |
|---|---|
| Left of the first line | The time. Possible forms: `10:00–11:00` (start and end), `10:00` (start only), `10:00–12/18 11:00` (ends on another day), "All day", `All day–12/18` (an all-day schedule lasting several days), "Due" (a deadline schedule). |
| Middle of the first line | The type label (such as "Interview"), in the type's color. When the schedule is past its end time but not yet marked as done, an extra "Ended" label appears next to it. |
| Right of the first line | The **✎** button (hovering shows "Edit"). Click it to open the "Edit schedule" window. |
| Second line | The title of the schedule. |
| Third line | "Company name · position" in blue (only the company name when the offer has no position). **Clicking it jumps to that company's offer detail page and opens the "Schedule" tab directly.** |
| Fourth line | "📍 location" (when a location is entered), "🔗 Open link" (when a link is entered; clicking it opens the link in a new tab), and the reminder setting (such as "⏰ 1 h before"; "⏰ No reminder" when set to no reminder). |
| Last | The notes (when entered). |

![The items on a schedule card](images/guide/ch12-entry-card.png)

How schedules are displayed:

- **Ended**: the whole card turns gray, and "🔗 Open link" and the "⏰" reminder setting are no longer shown. A schedule with an end time has ended once its end time has passed; a schedule without an end time has ended once its start time has passed; all-day and deadline schedules end only after midnight of that day (of the last day, for multi-day ones).
- **Done**: the card is paler and the title is struck through. A done schedule that is also past its end time is grayed out as well.

![Ended and done schedules](images/guide/ch12-entry-states.png)

A **deadline marker** in the card is shown as a row with a red edge, with a red dot in front of the label; it actually reads "● ⚑ Reply deadline":

- "Reply deadline" label + company name: click it to jump to that company's offer detail page.
- "ES deadline" label + company name, with "ES name · version name" on the line below: click it to jump to the "ES" tab of that company's offer detail page [14-8 Creating a company version on the offer detail page](#14-8-creating-a-company-version-on-the-offer-detail-page); if the offer this version belongs to has been deleted, it jumps to the "Entry sheets" page.
- Deadline markers whose date has already passed are shown in gray.

!["Reply deadline" and "ES deadline" markers](images/guide/ch12-deadline-markers.png)

#### The "Next 7 days" card

The card in the lower right lists, by date, the schedules in the next 7 days that **have not been marked as done**. The number to the right of the title is the count.

- The range is usually the 7 days starting tomorrow; when the card above shows tomorrow (whether it switched automatically or you clicked tomorrow yourself), it is the 7 days starting the day after tomorrow.
- Each date is a small heading line, with "Tomorrow" or "In n days" on its right. **Click the date** to make the calendar jump to that day and select it.
- Under each date are that day's schedule cards, with the same content and buttons as in the "one day" card ("✎" to edit, click the company name to jump to the offer).
- When there is nothing, it shows "Nothing scheduled in the next 7 days".
- Only schedules are listed here: no "Reply deadline" or "ES deadline" markers, no done schedules, and no schedules of companies whose status is "Declined", "Rejected" or "Closed".

![The "Next 7 days" card](images/guide/ch12-upcoming-card.png)

#### Jumping from a schedule to its offer

On any schedule card on the right, click the blue **company name · position** to open the "Schedule" tab of that company's offer detail page. [9-6 Schedule tab](#9-6-schedule-tab)

![The "Schedule" tab of the offer detail page, opened by clicking the company name](images/guide/ch12-jump-to-offer.png)

### 12-3. Adding, editing and deleting schedules on the Calendar page

The schedules on the Calendar page and the schedules on the "Schedule" tab of the offer detail page are **the same data**: whichever side you add or change them on, the other side follows. [9-6 Schedule tab](#9-6-schedule-tab)

> [!IMPORTANT]
> Every schedule must belong to a company (an offer). **You cannot add a schedule that does not belong to any company.** If the company the event belongs to is not in your list yet, add that offer first. [7-2 Adding by hand](#7-2-adding-by-hand)

#### Adding a schedule

1. Open the "Add schedule" window in any of the following ways:
   - Click **+ Add schedule** in the upper-right corner of the calendar: the start time defaults to 10:00 on the day shown in the card on the right.
   - Click the **+** to the right of the title of the "one day" card: same as above.
   - **Double-click** a day's cell in the month view: the start time is 10:00 on that day.
   - **Double-click** an empty spot on the timeline in the week view: the start time is the half hour or full hour at the spot you double-clicked.

   ![The "Add schedule" window](images/guide/ch12-add-dialog.png)

2. In the "Company" dropdown at the top, choose which offer this schedule belongs to (required). The options read "company name · position" and are ordered by most recently updated; before you choose, it shows "Choose an offer…".

   ![Choosing which offer the schedule belongs to in "Company"](images/guide/ch12-add-pick-offer.png)

3. Fill in the items below as needed (see the table below).

   ![The "Add schedule" window with the items filled in](images/guide/ch12-add-filled.png)

4. When you are done, just close the window. **There is no "Save" button** (see "Automatic saving" below).

> [!NOTE]
> The "Company" dropdown does not list offers whose status is "Declined", "Rejected" or "Closed" (schedules of these companies are not shown on the Calendar page). If you need to record a schedule for one of them, add it on the "Schedule" tab of that company's offer detail page.

| Item | Description |
|---|---|
| "Company" (required) | Which offer this schedule belongs to. It appears only when you create a schedule on the Calendar page; **once saved, it cannot be moved to another company** (this item is not in the edit window). |
| "Type" | Pick one of 8 buttons: "Interview", "Casual talk", "Info session", "Test", "Aptitude test", "Internship", "Deadline", "Other". The default is "Interview". When you click "Deadline", the "Kind" below switches to "Deadline" automatically (you can still change it to another kind by hand afterward). |
| "Kind" | Pick one of 3 buttons; the default is "Timed". "Timed": has a specific start (and end) time, such as an interview. "All day": has only dates, no times of day, and can last several days. "Deadline": has only one deadline date and no end, suited to things like "submit by a certain day". |
| "Title" | The name of the schedule, such as "First interview". **If left empty, the type's name is used as the title automatically** (such as "Interview"). Up to 300 characters. |
| "Start" (required) | Date and time of day. "All day" has only a date; with "Deadline", this item is named "Due" and also has only a date. |
| "End" | Date and time of day; optional. For a new schedule, the end date is already filled in with the same day as the start, and only the time of day is empty. For "Timed", leaving the end time empty means there is no end time; for "All day", choosing an end date later than the start makes a multi-day schedule. "Deadline" does not have this item. |
| "Location" | An address or venue for in-person events; for online ones, you can enter the name of the meeting platform. Up to 300 characters. Not shown by default for "Deadline". |
| "Reminder" | How long in advance to remind you; see [Reminders and desktop notifications](#12-4-reminders-and-desktop-notifications). The default is "1 h before". |
| "Meeting link" | The URL to open (with "Deadline" this item is called "Link"). Once filled in, "🔗 Open link" appears on the schedule card. Up to 1000 characters. |
| "Notes" | Things to bring, points to watch and so on. Up to 5000 characters. |

![How the items in the window change for "All day" and "Deadline"](images/guide/ch12-form-modes.png)

About entering dates and times:

- Clicking a date box opens a small calendar: click **‹ / ›** to change the month; click the year and month in the middle to switch to a table of the 12 months (‹ / › then change the year); click **Today** in the lower-right corner to pick today directly.
- In the "End" date box, you cannot pick a day earlier than the start (those days are grayed out), and **Clear** in the lower-left corner empties the end date. The "Start" date box has no "Clear".
- When you change the start date, the end date moves by the same number of days, so a schedule within one day stays within one day after its date changes.
- Enter the time of day in the input box to the right of the date.

![The small calendar for picking a date](images/guide/ch12-date-picker.png)

#### Automatic saving

The "Add schedule" and "Edit schedule" windows have no save button; changes are saved automatically:

1. About half a second after each change, the bottom of the window first shows "Saving…" and then "Saved automatically".

   !["Saved automatically" at the bottom of the window](images/guide/ch12-autosaved.png)

2. A new schedule is created on **the first change** (for example, choosing a company) once all required items are filled. Only after it is created do the two buttons **Delete** (left) and **✓ Mark as done** (right) appear at the bottom of the window.
3. If you open the window and close it without changing anything, no schedule is created.
4. Ways to close the window: click **✕** in the upper-right corner, click the darkened area outside the window, or press Esc. If there are changes not yet saved when you close it, they are saved first and then the window closes.
5. After each save, the calendar behind the window, the cards on the right and the reminders update immediately.

When the content cannot be saved, the bottom of the window explains why in red; once you correct it, it saves again automatically:

| Red message | Cause |
|---|---|
| "Please choose a company" | You have not chosen an offer in "Company" yet. |
| "Please enter a start time" | The start date is empty. |
| "Please enter the start time of day" | A "Timed" schedule has no start time of day (for example, after changing an all-day schedule to "Timed"). |
| "The end cannot be before the start" | The end is earlier than the start. |

![Red message at the bottom of the window when a required item is missing](images/guide/ch12-form-error.png)

Text longer than the character limits in the table above cannot be saved either. In that case a red-edged error message pops up in the lower-right corner; shorten the text and try again.

> [!WARNING]
> Because saving is automatic, as soon as you choose a company in the "Add schedule" window, a schedule has already been created (named after its type, such as "Interview", if the title is left empty). If you only opened it to look and do not want to add anything, click **Delete** before closing, or close it directly without changing anything.

> [!NOTE]
> A new schedule also adds an entry to that company's "Progress log", dated at the schedule's start time; when you later edit the schedule, this entry is updated with it, and when you delete the schedule, the entry is deleted too. [9-5 Overview tab](#9-5-overview-tab)

#### Editing a schedule

1. Open the "Edit schedule" window in any of the following ways:
   - In the "one day" or "Next 7 days" card on the right, click the **✎** in the upper-right corner of the schedule.
   - In the week view, click a block on the timeline, or click a schedule in the "All day" row.

   ![The "Edit schedule" window](images/guide/ch12-edit-dialog.png)

2. Change any item directly; changes are saved automatically (as above).
3. Close the window.

#### Marking as done

1. Open the "Edit schedule" window for the schedule.
2. Click **✓ Mark as done** in the lower-right corner. The button turns into a green **✓ Mark as not done**; click it again to undo.

   ![After marking as done, the button changes to "✓ Mark as not done"](images/guide/ch12-mark-done.png)

After a schedule is marked as done:

- It is paler and struck through on the calendar and in the cards, and stays on its original date.
- It no longer appears in "Next 7 days", is no longer counted in the number next to "Calendar" in the left menu, and no longer triggers reminders.

#### Deleting a schedule

1. Open the "Edit schedule" window for the schedule.
2. Click the red **Delete** in the lower-left corner.
3. A confirmation box titled "Delete schedule" appears, reading `Delete the schedule "(title)"?`. Click **Delete** to confirm, or click **Cancel** to keep it.

   ![The confirmation box before deleting a schedule](images/guide/ch12-delete-confirm.png)

4. After deletion the window closes, and "Schedule deleted" appears in the lower-right corner.

   ![The message in the lower-right corner after deletion](images/guide/ch12-delete-toast.png)

> [!CAUTION]
> Deletion cannot be undone. If an external calendar is connected, the matching event in the external calendar is also deleted at the next sync.

### 12-4. Reminders and desktop notifications

#### How reminders work

While the app page is open, it checks about once a minute the schedules within 14 days from today that are not done. When a schedule's reminder time comes, it reminds you once:

- **In-page reminder**: a message with an orange-yellow left edge pops up in the lower-right corner of the page, starting with "⏰", and disappears automatically after about 12 seconds. It pops up whichever page of the app you are on.
- **Desktop notification**: if the browser already allows this app to send notifications, a system notification also pops up on your computer at the same time, titled "Schedule reminder", with the same content as the in-page reminder. **Clicking this notification** brings you back to the app window and opens the "Schedule" tab of that company's offer detail page.

![A schedule reminder in the lower-right corner of the page](images/guide/ch12-reminder-toast.png)

The reminder text takes these forms:

| Text | When it appears |
|---|---|
| `(company) "(title)" starts in n min` | A timed schedule, within 90 minutes of its start. |
| `(company) "(title)" starts at (time)` | A timed schedule that starts today, more than 90 minutes before its start (for example, when set to 3 h before). |
| `(company) "(title)" starts on (date) at (time)` | A timed schedule that starts on a later day (for example, when set to 1 day before or 3 days before), such as `XX Co. "First interview" starts on 12/11 at 10:00`. |
| `(company) "(title)" has started` | A timed schedule whose start time has already come or passed when the reminder fires. |
| `(company) "(title)" is today` | An all-day schedule, today (or one that started earlier and is still going on today). |
| `(company) "(title)" is tomorrow (date)` | An all-day schedule set to 1 day before, such as `XX Co. "First interview" is tomorrow (12/11)`. |
| `(company) "(title)" is in n days (date)` | An all-day schedule set to 2 or more days before, such as `XX Co. "First interview" is in 3 days (12/13)`. |
| `(company) "(title)" is due today` | A deadline schedule, due today. |
| `(company) "(title)" is due tomorrow (date)` / `… is due in n days (date)` | A deadline schedule, when the reminder is set 1 or more days ahead. |

#### Setting how far in advance to remind

This is set separately for each schedule. Choose it in the "Reminder" dropdown of the "Add schedule" or "Edit schedule" window:

| Option | Meaning |
|---|---|
| "No reminder" | No reminder for this schedule. |
| "At start" | Reminds you at the start time. |
| "10 min before" | 10 minutes before the start. |
| "30 min before" | 30 minutes before the start. |
| "1 h before" | 1 hour before the start (**default**). |
| "3 h before" | 3 hours before the start. |
| "1 days before" | 24 hours before the start. |
| "3 days before" | 72 hours before the start. |

For schedules synced in from an external calendar, the lead time may not be one of the options above (for example, 15 minutes before). In that case the drop-down shows an extra option with its current setting (such as "15 min before"); you can keep it, or choose one of the options above instead.

![Options in the "Reminder" dropdown](images/guide/ch12-remind-options.png)

The "⏰ 1 h before" on a schedule card is that schedule's current reminder setting.

> [!NOTE]
> All-day and deadline schedules have no specific time of day, so their "start" is taken as **0:00 on that day**. For example, "At start" is 0:00 on that day, "1 h before" is 23:00 the day before, "1 days before" is 0:00 the day before, and "3 days before" is 0:00 three days before. Once that moment has passed, you are reminded once as long as the app page is open (or the first time you open the app page afterward).

#### What is and is not reminded

Reminded: every schedule that has a reminder time and has not been marked as done (including schedules added after the AI parsed them from messages or mails, and schedules synced in from an external calendar with a reminder).

Not reminded:

- Schedules whose "Reminder" is set to "No reminder".
- Schedules already marked as done.
- Schedules of companies whose offer status is "Declined", "Rejected" or "Closed".
- The "Reply deadline" and "ES deadline" markers on the calendar (they are not schedules). If you want a reminder for them, add a separate schedule of the "Deadline" type.
- Schedules whose start date is more than 14 days away (they are checked only once they come within 14 days).

#### When the app or the page is closed

> [!IMPORTANT]
> Reminders are sent by the app page open in your browser. **If you close the app's browser tab or quit the app (close the black window you started it from), there are no reminders at all**, and no desktop notifications either. On days you need reminders, keep the app running and keep the app page open in your browser (you can switch to other tabs or minimize the browser).

If you missed a reminder time, you are still **reminded once afterward** as long as you reopen the app page before the following limits:

| Schedule | Limit for the late reminder |
|---|---|
| Timed schedule with an end time | Before the end time. |
| Timed schedule without an end time | Within 15 minutes after the start. |
| All-day schedule, deadline schedule | Before the end of that day (for an all-day schedule lasting several days, before the end of the last day). |

Multi-day schedules that started yesterday or earlier and have not ended today are also reminded once, if they have not been reminded yet.

Other things to know:

- Each schedule is reminded only once. The record of "already reminded" is kept in the current browser (up to the latest 300 entries), so reloading the page does not remind you again; in another browser, or after clearing the browser data, you may be reminded once more.
- After you change a schedule's start time or its "Reminder" setting, it reminds you again according to the new setting.
- The check runs once a minute, so a reminder may come up to a minute later than the set time.
- If an external calendar is connected, the calendar app on your phone also reminds you with the same lead time, which you can rely on when the app is not open (see [Behavior after syncing with an external calendar](#12-5-behavior-after-syncing-with-an-external-calendar)).

#### Turning on desktop notifications

In-page reminders need no setup. Desktop notifications, however, need the browser to allow this app's address to send notifications; turn them on from the Calendar page:

1. Open the **Calendar** page.
2. Click **🔔 Enable desktop notifications** to the left of "+ Add schedule" at the top right of the calendar.

   ![The "🔔 Enable desktop notifications" button on the Calendar page](images/guide/ch12-notify-button.png)

3. The browser shows a prompt asking whether to allow this site to send notifications; choose allow.
4. The button changes to "🔔 Desktop notifications on".

   ![Desktop notifications on](images/guide/ch12-notify-on.png)

From then on, when a schedule's reminder time comes, a desktop notification pops up on your computer in addition to the message in the lower-right corner of the page.

Other text that may appear in the button's place:

| Shown | Meaning and what to do |
|---|---|
| "🔔 Notifications are blocked by the browser; allow them in the site settings" | You chose block in the prompt, or blocked notifications in the browser before. Clicking the button also pops up the same red message at the bottom right. To restore them, see "Restoring after being blocked" below. |
| "🔔 This browser does not support desktop notifications" | This browser does not support desktop notifications sent from web pages; you get only the in-page reminders. |

> [!NOTE]
> - The permission is remembered per "browser + address". If you switch browsers, or open the app with `127.0.0.1` instead of `localhost`, you need to turn it on again.
> - Even if the browser allows it, you will not see desktop notifications if your computer's system has turned off notifications for that browser or a do-not-disturb kind of mode is on. Check the system's notification settings as well.

#### Turning off desktop notifications, and restoring them after the browser blocked them

The app can only turn desktop notifications on, not off; both turning them off and restoring them are done in the browser's site settings:

1. Open the app in the browser you normally use (<http://localhost:10010>).
2. Open the browser's permission settings for the current site. In most browsers you can get there by clicking the icon next to the URL in the address bar, or you can find the place in the browser's own settings where permissions are managed per site (the menu names and locations differ between browsers; if you cannot find them, check the help of the browser you use).

3. Find the "Notifications" item:
   - **Turning off desktop notifications**: change it to block (or back to default). In-page reminders are not affected.
   - **Restoring after being blocked**: change it to allow.
4. Go back to the app page and reload it once.

If you only want no reminder for one schedule, just choose "No reminder" in that schedule's "Reminder".

### 12-5. Behavior after syncing with an external calendar

For the steps to connect Google Calendar or Apple Calendar (iCloud), see [6-5 Calendar sync](#6-5-calendar-sync). This section explains what happens after you connect. Google and iCloud can be connected at the same time, and each syncs independently.

#### Where the sync button and status are

There is no sync button on the Calendar page. Sync actions and status are all in the **Calendar sync** card on the **Settings** page. Once connected, each calendar has these items:

| Item | Description |
|---|---|
| "Account" | The connected account, with the **Disconnect** button on its right. |
| "Sync with" | Which calendar the schedules are written to. **+ New calendar** on its right creates a new calendar in the account and sets it as the sync target. |
| "Sync now" | The **Sync now** button; to its right is "Last synced: (time)", or "Not synced yet" if it has never synced. |
| Sync result | A line of text below the button showing the result of the latest sync; in red when it failed. This line is kept only while the app is running and disappears after you restart the app. |
| Deletion record | When a sync has deleted schedules in the app because their events were deleted in the external calendar, a collapsible list "Schedules deleted here because their event was deleted in the calendar (latest N)" appears below the button; see "Deleting an event in the external calendar" below. |
| "Live sync" | "On" or "Off". The default is off. |
| "Scheduled sync" | Syncs automatically at a fixed interval; the default is "Off". When on, "Next run: (time)" is shown on its right. |

![A connected calendar in the "Calendar sync" card on the "Settings" page](images/guide/ch12-sync-card.png)

#### What is synced

The **schedules** in the app are synced to the external calendar, limited to schedules whose **start time is between 30 days ago and 365 days ahead**. Schedules outside this range are not newly written to the external calendar.

- The schedules of all companies are synced, including schedules already marked as done and schedules of companies whose status is "Declined", "Rejected" or "Closed" (these are not shown on the app's Calendar page but still stay in the external calendar).
- The "Reply deadline" and "ES deadline" markers are not schedules and are **not** synced to the external calendar.

What a schedule looks like in the external calendar:

| Item in the external calendar | Content |
|---|---|
| Title | "Company name · schedule title". When the schedule title already contains the company name, only the schedule title is used. |
| Time | Same as the schedule (in this computer's time zone). **A schedule without an end time is shown as 1 hour long in the external calendar.** |
| All day | "All day" and "Deadline" schedules become all-day events; multi-day all-day schedules become all-day events spanning several days. |
| Location | The schedule's "Location". |
| Description | The schedule's "Notes"; when a link is entered, the link is appended after the notes (with a blank line in between). |
| Reminder | The same lead time as the schedule's "Reminder" (a pop-up reminder). When the schedule is set to "No reminder", this event in the external calendar has no reminder either. Any reminders the event already had are replaced with this one. |

The following are **not** synced and exist only in the app: the schedule's "Type", whether it is "Mark as done", and the "Deadline" kind itself (in the external calendar it is just an all-day event).

#### When syncing happens

Syncing happens only in these three cases:

1. **Manually**: click **Sync now** under "Settings" → "Calendar sync".
2. **Live sync**: after you set "Live sync" to "On" (the lower-right corner shows "Live sync on"), each time you add, edit or delete a schedule or mark one as done in the app, a sync runs automatically about 3 seconds later. Several changes in a row are combined into one sync. When you set it back to "Off", the message "Live sync off" appears.

   ![Turning on "Live sync"](images/guide/ch12-auto-sync-on.png)

3. **Scheduled sync**: after you choose an interval ("Every 30 min" to "Every 24 h") in the "Scheduled sync" drop-down list, the app syncs automatically at that interval; see [6-5 Calendar sync](#6-5-calendar-sync) for how to set it.

> [!IMPORTANT]
> - Syncing happens only while the app is running.
> - Changes you make on your phone or in a calendar app reach the app only at **the next sync**: when you click "Sync now", when you change any schedule in the app with "Live sync" on, or when "Scheduled sync" comes due. To bring outside changes back regularly, turn on "Scheduled sync"; to see a change right away, click **Sync now** once by hand.
> - When "Live sync" is off, changes in the app are not written to the external calendar automatically either; you need to sync manually.
> - Syncs that "Live sync" and "Scheduled sync" run automatically do not pop up a message (except while the Settings page is open). To see the result, look at the line of text below "Sync now" on the "Settings" page.

#### Syncing manually

1. Click **Settings** in the left menu and find the "Calendar sync" card.
2. In the section of the calendar you want to sync, click **Sync now**. The button changes to "Syncing…" and cannot be clicked for the moment.

   ![Sync in progress](images/guide/ch12-sync-running.png)

3. When the sync finishes, the result pops up in the lower-right corner, the same line of text appears below the button, and the "Last synced" time is updated (not updated when it fails).

   ![The result after the sync finishes](images/guide/ch12-sync-done.png)

On success, the result is a line like this:

```text
Done: calendar 2 created, 1 updated, 0 deleted; app 1 imported, 0 updated, 0 deleted; 0 conflicts
```

| Number | Meaning |
|---|---|
| Calendar created | The number of schedules in the app written to the external calendar for the first time. |
| Calendar updated | The number changed in the app and updated in the external calendar. |
| Calendar deleted | The number of events deleted in the external calendar because their schedules were deleted in the app. |
| App imported | The number of events newly imported from the external calendar as schedules. |
| App updated | The number changed in the external calendar and updated in the app. |
| App deleted | The number of schedules deleted in the app because their events were deleted in the external calendar. |
| Conflicts | The number of items changed on both sides and resolved by "the newer side wins". |

When syncing is not possible or fails:

| Symptom / message | What to do |
|---|---|
| The **Sync now** button is gray | No sync target has been chosen yet ("Sync with" shows "Pick a calendar"). First choose a calendar in "Sync with", or click "+ New calendar". |
| "Sync failed: the calendar refused the sign-in, please connect again" | The authorization is no longer valid (for example, you revoked it in your Google account, or the app-specific password was deleted). Click **Disconnect** and connect again. |
| "Sync failed: (error)" | Most likely a network problem. Check your network and click **Sync now** again. If a sync fails partway, the part completed before the failure is kept, and the next sync finishes the rest. |

Failure messages appear in two places: the red-edged message in the lower-right corner of the page, and the red text below the "Sync now" button. More detailed error information (technical details) is printed in the terminal (the black window) you started the app from.

![Messages when a sync fails](images/guide/ch12-sync-failed.png)

#### How changes in the external calendar come back to the app

All of the following changes take effect at **the next sync**.

**Changing an event synced over by the app**

If you change the title, time, all-day setting, location, description or reminder in the external calendar, the schedule in the app changes accordingly after syncing.

- The "company name · " at the start of the title is removed automatically, and the rest becomes the schedule title.
- A link at the end of the description is split off, and the rest becomes the notes.
- The schedule's type and done status are not affected.
- For how the reminder is taken, see "Differences between Google and iCloud" below. If the lead time set in the external calendar is not one of the 8 options in the app's "Reminder" dropdown (for example, 15 minutes before), the app still reminds you at that time, the schedule card shows it as usual (such as "⏰ 15 min before"), and when you open the edit window, the "Reminder" dropdown also has this option.

**Both sides changed the same schedule**

**The side changed later** wins, and the change on the other side is overwritten. The "Conflicts" number in the result goes up by 1.

**Deleting an event in the external calendar**

> [!WARNING]
> If you delete an event that the app synced over in the external calendar, at the next sync **the matching schedule in the app is deleted as well** (together with its entry in the "Progress log"), and it cannot be restored. If you just do not want to see it in your phone's calendar, do not delete the event.
>
> Schedules deleted this way are listed in the collapsible list "Schedules deleted here because their event was deleted in the calendar (latest N)" below "Sync now" in "Settings" → "Calendar sync" (it expands automatically when the latest sync deleted some; up to 20 are kept). Each line shows "date and time company · title" and the deletion time. If one was deleted by mistake, you can add it again from there; see [6-5 Calendar sync](#6-5-calendar-sync).

**Deleting a schedule in the app**

At the next sync, the matching event in the external calendar is deleted as well.

**Creating an event in the external calendar**

An event you create yourself in the external calendar is imported as a schedule only if all of the following conditions are met:

1. **The event's title contains the company name of an offer.** The comparison ignores words such as "株式会社", "（株）", "㈱", "有限会社", "合同会社", "Inc.", "Co., Ltd.", "Ltd.", "Corporation" and "Corp.", as well as spaces, upper/lower case and full-width/half-width differences. For example, if the company is "株式会社○○", a title of "○○ 一次面接" works. Company names shorter than 2 characters after removing these words are not matched.
2. It is not a recurring event (events that repeat weekly or monthly are never imported).
3. Its start time is between 30 days ago and 365 days ahead, and the calendar the event is in is the one chosen in "Sync with".

How it is handled on import:

- The schedule goes to the company mentioned in the title. When the title contains several company names, the longest name wins; if that still does not decide it, active offers ("Reviewing", "In selection", "On hold", "Offered") are preferred, then the most recently updated one.
- All-day events are imported as "All day" schedules and the rest as "Timed" schedules; nothing is imported as a "Deadline" schedule.
- The type is decided automatically from words in the title (case-insensitive, checked in the order below; the first match wins): contains "面接", "面试" or "interview" → "Interview"; contains "説明会", "说明会", "宣讲", "セミナー", "seminar" or "briefing" → "Info session"; contains "面談", "面谈", "カジュアル" or "casual" → "Casual talk"; contains "適性", "适性", "SPI" or "玉手箱" → "Aptitude test"; contains "テスト", "試験", "笔试", "test" or "coding" → "Test"; contains "インターン", "实习" or "intern" → "Internship"; none of these → "Other". If it is decided wrongly, you can change it in the app.
- The reminder follows the event's reminder; for how it is taken, see "Differences between Google and iCloud" below. When the event has no usable reminder, the schedule is set to "No reminder".
- As with adding manually, an imported schedule also adds an entry to that company's "Progress log".
- If the company already has a schedule with **exactly the same start time** that has not been synced yet, no new one is created; instead the two are linked as the same schedule (the newer side's content wins).

Events whose title contains no company name (your private plans and so on) are **not read as schedules, and the app does not change or delete them**.

> [!TIP]
> To note an interview directly in your phone's calendar and have it come into the app, just put the company name in the title, for example "○○ 二次面接".

**Differences between Google and iCloud**

When reading events from the external calendar, the two calendars are handled differently on the following two points:

| Item | Google Calendar | Apple Calendar (iCloud) |
|---|---|---|
| Reminder | Only notifications **set individually** on the event are used; if there are several, the one with the shortest lead time is taken. When the event uses only the calendar's default notifications and has none set individually, the schedule is set to "No reminder". | Only reminders of the "some time before the start" kind are recognized; if there are several, the first one listed in the event is taken. Reminders set to a fixed time are skipped. When there is no usable reminder, the schedule is set to "No reminder". |
| Link | If an event you created has a Google Meet meeting link, it becomes the schedule's link. | The address in the event's "URL" field becomes the schedule's link. |

For both calendars, the lead time is capped at 14 days.

#### Switching the synced calendar

After you change "Sync with" to another calendar, the message "Calendar switched: the next sync writes the schedules into the new calendar; events already in the old one stay there" appears (if the previous calendar had never been synced, the message is "Calendar set: the next sync writes the schedules into it"); when you create one with "+ New calendar", the message is `Created the calendar "(name)" and set it as the one to sync with`. In all these cases, "Last synced" goes back to "Not synced yet", and the previous result line below the button is no longer shown. In other words: the events already written to the old calendar stay as they are and are no longer updated; the new calendar receives all schedules within the range at the next sync.

![Switching the synced calendar](images/guide/ch12-switch-calendar.png)

#### After disconnecting

1. Under "Settings" → "Calendar sync", click **Disconnect** to the right of the account.
2. A confirmation box titled "Please confirm" appears, reading "Disconnect (calendar name)? The events in the calendar and the schedules in this app both stay; they just stop syncing." Click **Disconnect** to confirm, or click **Cancel** to stay connected.

   ![The confirmation box before disconnecting a calendar](images/guide/ch12-disconnect-confirm.png)

3. "Disconnected" appears in the lower-right corner.

After disconnecting:

- The events already in the external calendar are not deleted, and the schedules in the app are all kept; the two sides just stop syncing with each other.
- From then on, changes and deletions on either side do not affect the other side.
- The "Live sync" setting is kept and still applies after you reconnect.
- When you later reconnect and sync, the app recognizes the events it wrote before and links them up again without creating duplicates; where the two sides differ, the side changed later wins. For schedules deleted in the app while disconnected, their events stay in the external calendar and are not imported again; delete them by hand in the external calendar if needed.

---

## 13. Overview (dashboard)

Click **Overview** in the left menu to open it. It is also the first page you see when you open the app. It sums up all your offers on one page: which companies are waiting for you to act, how many companies are in each status, how many offers you received recently, and what schedules and deadlines are coming up.

![The whole Overview page](images/guide/ch13-page-overview.png)

The numbers on the page are counted **at the moment the page opens**. They do not update automatically while you stay on the page; to see the latest numbers, switch to another page and back, or reload the browser. While the data has not been read yet, it shows "Loading…"; when reading fails, "Failed to load: …" and a **Retry** button are shown in the middle of the page (the same message also pops up in the lower-right corner). Make sure the app is still running, then click **Retry** to read the data again.

![The Overview page when reading fails](images/guide/ch13-load-failed.png)

From top to bottom, the page shows: "Companies to deal with" (only when there are any), five number cards, three statistics cards (by status, offers received per month, source performance) and three list cards (upcoming schedule, reply deadlines, next actions). When the window gets narrower, the cards automatically rearrange into two columns or one.

### 13-1. Companies to deal with

This card has a blue border and **appears only when some companies need your attention**; when there are none, the whole card is not shown.

![The "Companies to deal with" card](images/guide/ch13-unread-card.png)

To the right of the title is a line of totals: "3 companies · 4 new messages · 2 new mails · 5 to-dos".

Below it, each company has a small card (in two columns, one column when the window is very narrow). Every company that meets the conditions is listed, with no upper limit. The companies that appear here are:

- companies with unread messages or unread mails (whatever the offer's status);
- or companies whose offer is still active ("Reviewing", "In selection", "On hold", "Offered") and whose AI analysis still has unconfirmed to-dos.

They are ordered by the time of the latest unread message / mail, most recent first; companies with no unread items and only to-dos come after them.

Each small card shows:

| Position | Content |
|---|---|
| Left | The company logo (a colored square with the first character when there is none) |
| First line in the middle | Company name, source icon (a small text tag for other sources), status label |
| Second line in the middle | Position (cut off if too long; hover over it to see the full text) |
| Upper right | Tags: "New messages 2", "New mail 1", "To-dos 3", each shown only when greater than 0 |
| Lower right | The time of the latest unread message / mail (not shown when there is nothing unread) |

![A small card in "Companies to deal with"](images/guide/ch13-unread-item.png)

Click anywhere on a small card to open that company's detail page ([Chapter 9 Offer detail page](#9-offer-detail-page)). The tags here are for display only and cannot be clicked separately as in the offer list. After you mark the messages / mails as read and confirm the to-dos on the detail page, the company is no longer listed here when you come back to the Overview.

> [!NOTE]
> The "To-dos" here count only the unconfirmed to-do items in the AI analysis; the "To-dos" tag in the offer list also includes schedule candidates you have not decided on, so the numbers for the same company may differ between the two places. Hovering over the "To-dos" tag here shows the explanation "To-dos of the AI analysis not dealt with yet: n".

### 13-2. The five number cards

A row of five cards. Each can be clicked and takes you to the "Offer list".

![The five number cards on the Overview page](images/guide/ch13-kpis.png)

| Card | What it counts | After clicking |
|---|---|---|
| "All offers" | The total number of offers, including declined, rejected and closed ones | Opens the offer list (with the default "Active" filter) |
| "Active" | The number of offers whose status is "Reviewing", "In selection", "On hold" or "Offered" | Opens the list showing only these four statuses |
| "Interviewing" | The number of offers whose status is "In selection" | Opens the list showing only "In selection" |
| "Offered" (number in green) | The number of offers whose status is "Offered" or "Accepted" | Opens the list showing only "Offered" and "Accepted" |
| "Added in last 7 days" | The number of offers whose received date is between 7 days ago and today (offers with no received date count by the date they were added to the app) | Opens the list sorted by received date (with the default "Active" filter; it does not show only the offers added in these days) |

![Clicking a number card opens the offer list with the matching filter](images/guide/ch13-kpi-click.png)

> [!NOTE]
> The list you see after clicking "All offers" hides declined, rejected and closed offers by default, so the list may have fewer rows than the number on the card. Change the list's status filter to "All" and they match. Likewise, "Active" on the Overview does not include "Accepted", while the list's "Active" filter does.

### 13-3. By status

The upper-right corner of the card shows the hint "Click to view".

The eight statuses each take one row: "Reviewing", "In selection", "On hold", "Offered", "Accepted", "Declined", "Rejected", "Closed". Each row consists of the status name (with a dot in the status's color in front), a horizontal bar and the count. The bar lengths are relative: the status with the most offers has the longest bar, and a status with 0 has no bar.

![The "By status" card](images/guide/ch13-pipeline.png)

- Hovering over a row shows "In selection: 2".
- Clicking a row opens the offer list showing only that status.

![Hovering over a status shows its count](images/guide/ch13-pipeline-tip.png)

### 13-4. Offers received per month

The upper-right corner of the card is labeled "Last 6 months".

Six bars stand for the last 6 months including this month, from earliest on the left to latest on the right. Above each bar is the number of offers received in that month (months with 0 show neither a number nor a bar), and below it is the month (such as "Dec"). The bar heights are relative: the month with the most offers is the tallest. Offers are assigned to months by their "Received date"; offers with no received date count by the date they were added to the app. Offers of all statuses are counted.

![The "Offers received per month" card](images/guide/ch13-monthly.png)

Hovering over a bar shows "2026-12: 2". This chart cannot be clicked.

### 13-5. Source performance

A table grouped by the offers' "Source", with the sources that brought the most offers at the top. Use it to compare which channels' offers are more likely to get further along.

![The "Source performance" card](images/guide/ch13-sources.png)

| Column | Meaning |
|---|---|
| "Source" | The source name. Click it to open the offer list showing only this source (with the default "Active" filter). |
| "Received" | The total number of offers from this source |
| "Interview+" | Of these, the number whose current status is "In selection", "On hold", "Offered" or "Accepted" |
| "Offered" | Of these, the number whose current status is "Offered" or "Accepted" |
| "Offer rate" | "Offered" ÷ "Received", rounded to a percentage |

> [!NOTE]
> This is counted by the offer's **current status**. For example, if an offer once went into selection and was later rejected, its current status is "Rejected", so it is not counted in "Interview+".

Source names are grouped by their exact text, so different spellings (such as "Website" and "Company website") count as two sources. Offers saved with "Source" cleared, when adding or editing them, have their source recorded as "Other" and are grouped under the "Other" row.

When there are no offers at all, this shows "No data".

### 13-6. Upcoming schedule

Lists the schedules in the calendar that have not ended yet (including ones in progress), from earliest to latest start time, **up to 8 items**.

![The "Upcoming schedule" card](images/guide/ch13-upcoming.png)

This card uses the same schedules as the Calendar page and the reminders, counted as follows:

- Only schedules not yet marked as done are listed.
- Only schedules of offers that have not ended are listed: schedules of offers whose status is "Declined", "Rejected" or "Closed" are not here ("Accepted" ones are listed as usual).
- Schedules that have already passed are not listed; schedules that have started but not yet ended are listed.
- Schedules of the "Deadline" type also appear.

Each item shows:

| Position | Content |
|---|---|
| First line | The schedule type label (such as "Interview", "Info session", "Test") and the schedule title |
| Left of the second line | Company name |
| Right of the second line | Date and time (all-day schedules show "All day", and schedules timed as a deadline show "Deadline") |

Click any item to open the "Schedule" tab of that company's detail page.

When there are no schedules at all, it shows "No upcoming events. Add interview times on an offer's detail page."

![The card when there are no schedules](images/guide/ch13-upcoming-empty.png)

### 13-7. Reply deadlines

Lists the offers you still need to reply to, ordered by deadline from nearest to farthest, **up to 8 items**.

![The "Reply deadlines" card](images/guide/ch13-deadlines.png)

To appear here, an offer must meet both conditions:

- Its status is one of "Reviewing", "In selection", "On hold" or "Offered";
- "Reply deadline" is filled in, and the deadline is today or later.

Offers whose deadline has already passed are not shown here.

Each item shows: the company name and position, the status label, the deadline, and "Today" or "in 5 days", for example "2026-12-15 · in 5 days". When the deadline is 3 days away or less (including today), the date is highlighted in orange. Click to open that company's detail page.

When no offer meets the conditions, it shows "No offers with a deadline soon".

> [!TIP]
> For offers synced from OfferBox / TechOffer, "Reply deadline" is filled in automatically when the site has a reply deadline, and it is updated to the site's latest content at each sync. For offers added manually, you need to fill it in yourself.

### 13-8. Next actions

Lists each offer's "Next action", **up to 8 items**. Those with an action date come first, earliest date first (overdue ones at the very top); those without a date come last.

![The "Next actions" card](images/guide/ch13-actions.png)

To appear here, an offer must meet both conditions:

- Its status is one of "Reviewing", "In selection", "On hold" or "Offered";
- "Next action" is filled in.

Each item shows: the content of the next action, the company name, the action date, and how far the date is from today:

| Display | Meaning |
|---|---|
| "2026-12-13 · in 3 days" | 3 days to go |
| "2026-12-10 · Today" | It is today (orange) |
| "2026-12-08 · 2 days overdue" | 2 days have already passed (orange) |
| "No date set" | No action date is filled in |

Click to open that company's detail page, where you can change the next action or mark it as done ([Chapter 9 Offer detail page](#9-offer-detail-page)).

When there are no actions, it shows "No pending actions".

The "Next actions" here are the "Next action" entries you fill in yourself; they are a different thing from the "To-dos" in "Companies to deal with", which come from the AI analysis.

---

## 14. Entry sheets

The ES (entry sheet, the application form Japanese companies ask you to fill in) feature lets you write the content that "every company asks for again" once, in one place, and then adapt it for each company. It has two parts:

- The **Entry sheets** page in the left menu: here you edit the single **base version** (the shared draft used for every company).
- The **ES** tab on each offer detail page: here you edit **the version for that company**, and you can have the AI rewrite it for that company and position.

> [!NOTE]
> The app only helps you prepare and keep the text of your ES; it does not submit anything to companies for you. When you are done, copy the content into the company's application form yourself. The app has no export, print or ID-photo upload feature.

### 14-1. How the base version and company versions relate

| Item | Base version | Company version |
|---|---|---|
| Where you edit it | The "Entry sheets" page in the left menu | The "ES" tab on the offer detail page |
| How many | Only one in the whole app, created automatically the first time you open the page | One per company (per offer), created by hand |
| What you can edit | Every field of the three sections "Basic information", "Education" and "Other content" | Only the modules in the "Other content" section, plus modules that belong to this company only |
| AI writing | None | Every text field in a module has it |
| Status and deadline | None | Yes |

> [!NOTE]
> This guide calls the ES for one particular company the **company version**. The interface does not use the words "company version"; the same thing appears in different places as "a version for …" (the text shown before it is created), "this version" (the **Delete this version** button) and "this company's ES" (the title of the delete confirmation). Modules that belong to this company only carry a "This company only" tag.

The key points:

- **Copied once, when created**: at the moment you create a company version, everything already filled in on the base version is copied over as its starting point.
- **Independent afterwards**: once created, changing text in the base version does not change the text in any company version, and changing text in a company version does not change the base version.
- **The field structure is shared**: adding, renaming, reordering or deleting modules in the "Other content" section of the "Entry sheets" page is reflected in every company version at once (a newly added module is empty in each company version; deleting a module also deletes what was filled in for it in every version).
- **"Basic information" and "Education" are the same for every company**: these two sections are filled in only on the "Entry sheets" page and are not shown in company versions.
- **You can compare and restore at any time**: in a company version you can look at the current text of the base version at any time and use it to overwrite a field (see [Comparing with the base version and restoring](#14-10-comparing-with-the-base-version-and-restoring)).

### 14-2. Layout of the "Entry sheets" page

Click **Entry sheets** in the left menu to open it. The first time you open it, an empty base version is created automatically; until it is ready, the page shows "Loading…". If loading fails, "Failed to load:" followed by the reason appears at the bottom right and the page stays empty; make sure the app is still running, then reload the page.

![Entry sheets in the left menu](images/guide/ch14-nav-entry-sheets.png)

From top to bottom the page has two parts:

1. **Section tabs**: three tabs, "Basic information", "Education" and "Other content". Click a tab and only that section's fields are shown below. To the right of each tab is a number such as `2/6`, meaning "fields filled in / total fields in this section" (a field counts as filled in as soon as it has any non-blank text). When a section has content that is not saved yet (being saved or failed to save), a small orange dot "●" appears on its tab; hovering over it shows "Saving".
2. **Field area**: all input boxes of the current section. Each field is "a label on top + an input box below".

![Layout of the Entry sheets page](images/guide/ch14-page-overview.png)

> [!NOTE]
> The built-in section, field and module names are shown in your interface language (in English in the English interface). But the ES is something you submit to Japanese companies, so **write the content in Japanese**. In the tables below, the original Japanese name is given in parentheses after the English name, so you can match it against the company's form.

### 14-3. Filling in and auto-save

None of the input boxes has a "Save" button; what you type is saved automatically.

1. Click any input box and type. As soon as you start typing, a gray "Saving…" appears to the right of that field's label, and "●" appears on the tab of its section.

   !["Saving…" shown after typing](images/guide/ch14-saving.png)

2. About 0.8 seconds after you stop typing, the app saves the field automatically.
3. Once saved, "Saving…" and "●" disappear. No message at all means it has been saved.

The kinds of input box:

- **Short text boxes** (name, school, enrollment date, etc.): single-line input with no format restrictions. "Date of birth", "Enrolled (year / month)" and the like are also plain text boxes; just write them the way the company's form expects (for example `2000/03/29`, `2020年4月`).
- **Long text boxes** (text, summary, details, etc.): when empty they show the gray hint "Write your answer here…". The box grows with its content, so no inner scroll bar appears. The character count is shown live at the bottom right, such as "312 chars".

![A long text box grows with its content and shows the character count at the bottom right](images/guide/ch14-textarea-count.png)

About the character count:

- The count includes every character: punctuation, spaces and line breaks each count as 1.
- Only long text boxes show a count; short text boxes do not.
- The app **does not warn you about a character limit**, and it does not cut text to a company's limit; check it against the company's form yourself. The only hard limit is 20,000 characters per field; beyond that, saving the field fails.
- No field is required; any of them can be left empty.

What happens when saving fails:

- A red "Save failed" appears to the right of the field's label, and "Auto-save failed:" followed by the reason pops up at the bottom right. The "●" on the section's tab also stays.
- The text you typed stays in the input box. If you keep typing in that field (even changing a single character), the app tries to save again.
- If you then click the left menu to leave the "Entry sheets" page, the app first tries to save once more; if that fails too, a confirmation "Leave this page?" appears, saying "Some content failed to auto-save. Leaving will lose these changes.". Click **Cancel** to stay on the page, or **Leave** to give up the changes that were not saved.
- If you close the browser tab or window directly, the app tries its best to send what is not saved yet; if a field failed to save, the browser shows its own "Leave this page?" prompt.

![Message shown when auto-save fails](images/guide/ch14-save-failed.png)

![Confirmation when leaving the page with unsaved content](images/guide/ch14-leave-confirm.png)

> [!TIP]
> If you want to close the browser right after typing, the safest way is to wait until "●" on the tab and "Saving…" have disappeared.

### 14-4. The "Basic information" section

It has 6 fixed fields that cannot be added, deleted or renamed.

| Section | Field | Input box | Notes / what to write |
|---|---|---|---|
| Basic information (基本情報) | Full name (氏名) | Short text | Your name. |
| Basic information (基本情報) | School (学校名) | Short text | The school you attend now (or graduated from last). Shown on the same row as "Faculty / department". |
| Basic information (基本情報) | Faculty / department (学部・学科) | Short text | Your faculty, department or graduate division. |
| Basic information (基本情報) | Mobile phone (携帯電話番号) | Short text | Your phone number. |
| Basic information (基本情報) | Email address (メールアドレス) | Short text | Your contact email. |
| Basic information (基本情報) | Date of birth (生年月日) | Short text | A plain text box with no date picker; type it yourself. |

![The Basic information section](images/guide/ch14-basic-info.png)

> [!TIP]
> The three fields "Full name", "School" and "Faculty / department" are also used by the AI reply feature for mail to write your signature. If they are empty, the signature in a reply drafted by the AI is left as "〇〇", with the message "The basic info of your entry sheet has no … yet", and **Fill it in ↗** next to it opens this page. See [11-8 Replying and drafting with AI](#11-8-replying-and-drafting-with-ai).

### 14-5. The "Education" section

The Education section consists of **education cards**, one card per stage of your education. A new base version comes with the 7 cards below; delete the ones you do not need, and rename, reorder or add cards as you like.

| Section | Card | Fields in the card | Notes / what to write |
|---|---|---|---|
| Education (学歴) | Elementary school (小学校) | School (学校名), Enrolled (year / month) (入学年月), Graduated (year / month) (卒業年月) | "Enrolled" and "Graduated" sit side by side on one row. |
| Education (学歴) | Junior high school (中学校) | School (学校名), Enrolled (year / month) (入学年月), Graduated (year / month) (卒業年月) | Same as above. |
| Education (学歴) | High school (高等学校) | School (学校名), Course (学科), Enrolled (year / month) (入学年月), Graduated (year / month) (卒業年月) | "School" and "Course" side by side; "Enrolled" and "Graduated" side by side. |
| Education (学歴) | University (specialized course) (大学（専科）) | University (大学名), Major / department (専攻・学科名), Enrolled (year / month) (入学年月), Graduated (year / month) (卒業年月) | Specialized courses, junior colleges, etc. If you have no such education, delete the whole card. |
| Education (学歴) | University (undergraduate) (大学（学部）) | University (大学名), Faculty / department (学部・学科名), Enrolled (year / month) (入学年月), Graduated (year / month) (卒業年月) | Undergraduate studies. |
| Education (学歴) | Graduate school (master's) (大学院（修士）) | Graduate school (大学院名), Graduate division / major (研究科・専攻名), Enrolled (year / month) (入学年月), (Expected) graduation (year / month) (卒業（予定）年月) | If you have not graduated yet, enter the expected year and month. |
| Education (学歴) | Graduate school (doctoral) (大学院（博士）) | Graduate school (大学院名), Graduate division / major (研究科・専攻名), Enrolled (year / month) (入学年月), (Expected) graduation (year / month) (卒業（予定）年月) | Same as above. |

All fields are short text boxes, and there is no required format for years and months.

![The Education section](images/guide/ch14-education.png)

For adding, renaming, reordering and deleting education cards, see [Adding, renaming, reordering and deleting cards](#14-7-adding-renaming-reordering-and-deleting-cards). A card created with **+ Add education** always has 4 fields: School (学校名), Major / department (専攻・学科名), Enrolled (year / month) (入学年月), Graduated (year / month) (卒業年月).

### 14-6. The "Other content" section

This section holds the content you write as essays, such as your self-PR and why you want to join. It consists of **module cards**, followed by one fixed field. A new base version comes with the following:

| Section | Card / field | Fields in the card | Notes / what to write |
|---|---|---|---|
| Other content (その他の内容) | Self-PR (自己PR) | Title (タイトル, short text), Text (本文, long text) | Sum yourself up in one sentence in the title, and write your full self-PR in the text. |
| Other content (その他の内容) | Research topic & summary (without research or a thesis: the expertise and skills your studies gave you) (研究テーマ・概要（研究/卒論が無い方は学業を通じて身につけた専門性やスキル）) | Title (タイトル, short text), Summary (概要, long text) | Put the name of your research topic in the title and describe the research in the summary. |
| Other content (その他の内容) | Why this company, and what you want to work on after joining (志望動機および入社後に取り組みたいこと) | Text (本文, long text) | Write a general draft in the base version, then tailor it to each company in its company version. |
| Other content (その他の内容) | Programming languages you can use, for how long, and your level (使用できるプログラミング言語、使用期間、レベル) | Details (内容, long text) | For example, one line per language as "language / how long / level". |
| Other content (その他の内容) | Qualifications and awards (取得資格、受賞歴) | (itself a long text field) | A fixed field, not a card: it cannot be renamed, deleted or dragged, and always comes after all module cards. **It exists only in the base version and is not shown in company versions.** |

![The Other content section](images/guide/ch14-other-content.png)

The first 4 are module cards, which you can rename, reorder and delete. A module created with **+ Add module** has just 1 field: Text (本文, long text). Use it to add other questions common on company forms (for example "What did you work hardest at as a student?"), with the question itself as the module name.

### 14-7. Adding, renaming, reordering and deleting cards

The following applies both to education cards in the "Education" section and to module cards in the "Other content" section. They work the same way; only the interface text differs.

#### Adding

1. Switch to the "Education" or "Other content" section and scroll to the bottom, where there is a dashed box: **+ Add education** (Education section) or **+ Add module** (Other content section).

   ![+ Add module at the bottom of the section](images/guide/ch14-add-card-trigger.png)

2. Click the dashed box. It turns into an input box with the hint "Education name" (or "Name"), and the cursor is placed in it.
3. Type a name (up to 100 characters) and click **Add** or press Enter.

   ![Type a name and click Add](images/guide/ch14-add-card-form.png)

4. The new card appears after all the cards of this section (in the "Other content" section, before the fixed field "Qualifications and awards"), with empty fields.

   ![The newly added module card](images/guide/ch14-add-card-result.png)

- To give up, click **Cancel** or press Esc; the dashed box returns.
- If you click "Add" with the name empty (or only spaces), "Please enter an education name" (or "Please enter a name") appears at the bottom right and no card is created.

#### Renaming

1. The name on the top line of a card is itself an input box (its border only shows when you hover over it). Click it and edit the text directly (up to 100 characters).

   ![Click the card name to edit it](images/guide/ch14-rename-card.png)

2. Press Enter or click outside the input box, and the new name is saved immediately.

- If you clear the name, it reverts to the previous name automatically.
- Built-in card names follow the interface language; once you rename a card yourself, it shows the text you typed in every interface language.

#### Reordering by drag and drop

1. Move the mouse to the **⋮⋮** handle to the left of the card name (hovering shows "Drag to reorder").
2. Hold the handle and drag the card onto another card. The target card shows a highlighted border, and the card being dragged becomes semi-transparent.

   ![Hold the handle and drag a card to reorder](images/guide/ch14-drag-card.png)

3. Release the mouse; the dragged card moves to the position of that card, and the new order is saved immediately.

- You can only drag by the handle. Other parts of the card cannot be dragged, so selecting text in an input box does not start a drag by accident.
- You can only reorder within the same section; you cannot drag an education card into "Other content".

#### Deleting

1. Click the red trash icon to the right of the card name (hovering shows "Delete").
2. A confirmation "Delete education" (or "Delete module") appears, saying "Delete "card name"? What you filled in for it in every version will also be deleted.".

   ![Confirmation before deleting a card](images/guide/ch14-delete-card-confirm.png)

3. Click **Delete** to confirm, or **Cancel** to give up.

> [!CAUTION]
> Deleting a card also deletes what was filled in for it in the base version and in **every company version**, and this cannot be undone. A deleted built-in card does not come back by itself either; you can only create a new empty one with "+ Add education" or "+ Add module" (a re-created module has only the single field "Text", not the original "Title" or other fields).

### 14-8. Creating a company version on the offer detail page

1. In the "Offer list", open a company's detail page and click **ES** in the tab bar.

   ![The ES tab before a company version exists](images/guide/ch14-offer-es-tab.png)

2. While this company has no version of its own yet, you see the heading "Prepare an ES for this company" and the text "Copy the base ES into a version for "company name", then edit "Other content"; AI can rewrite each field for this company and position.".
3. Click **Create from the base**. The button briefly shows "Creating…".
4. When it is done, the page turns into the editor for this company's version. The number 1 appears on the "ES" tab, and an "Entry sheets" card is added to the "Overview" tab of the detail page, showing this version's status, name (written as "ES · version name") and deadline; click it to go back to the "ES" tab.

   ![The company version editor after creation](images/guide/ch14-offer-es-created.png)

   ![The Entry sheets card on the Overview tab](images/guide/ch14-overview-es-card.png)

What happens automatically on creation:

- The version name is set to "company name (position)"; if the offer has no position, just the company name. The name cannot be changed in the interface afterwards.
- Everything filled in on the base version at that time is copied over.
- The status defaults to "Draft" and the deadline is empty.

> [!TIP]
> It is a good idea to make the base version fairly complete on the "Entry sheets" page first, and only then create versions for each company. That gives every company a better starting point and gives the AI more material when rewriting.

### 14-9. The company version editor

At the top of the editor is this version's information: the version name on a line of its own, and the status drop-down, "Deadline" and "Delete this version" on the line below.

| Item | Description |
|---|---|
| Version name | Such as "company name (position)". |
| Status drop-down | Four options, "Draft", "Submitted", "Passed" and "Failed"; the default is "Draft". Saved as soon as you choose. You need to update the status yourself; the app never changes it automatically. |
| "Deadline" | Click it to open a calendar and pick a date; saved as soon as you pick. **Today** at the bottom of the calendar picks today directly, and once a date is set, **Clear** also appears for emptying the deadline. Click the year and month at the top of the calendar to switch to picking by month. |
| **Delete this version** | Deletes this company's version; see [Deleting and re-creating a company version](#14-13-deleting-and-re-creating-a-company-version). |

![Version information at the top of a company version](images/guide/ch14-version-header.png)

![Status options of a company version](images/guide/ch14-version-status.png)

![Picking a deadline](images/guide/ch14-version-deadline.png)

> [!NOTE]
> A version that has a deadline and whose status is still "Draft" is shown as "ES deadline" on that date in the calendar; once the status is changed to "Submitted", "Passed" or "Failed", it is no longer shown. See [12-1 Opening the calendar and the page layout](#12-1-opening-the-calendar-and-the-page-layout).

Below that come the module cards of the "Other content" section, and every field in every card can be edited:

- **Shared modules**: the modules in the "Other content" section of the base version (self-PR, why this company, etc., plus any modules you added on the "Entry sheets" page). They have a **Compare with base** button at the top right of the card.
- **Modules for this company only**: modules that belong to this company only. Their name is followed by a "This company only" tag, and at the top right there is a red text button, **Delete**.

![Shared modules and modules for this company only](images/guide/ch14-offer-es-cards.png)

Typing and auto-save work the same as on the "Entry sheets" page ("Saving…" appears as soon as you type, the field is saved about 0.8 seconds after you stop typing, a failure shows "Save failed" with "Auto-save failed: …" at the bottom right, and long text boxes show a character count). When you switch to another tab or leave the detail page, the app first sends anything not yet saved; if some content still failed to save, a "Leave this page?" confirmation appears just as on the "Entry sheets" page ("Some content failed to auto-save. Leaving will lose these changes."). Click **Cancel** to stay, or **Leave** to give up the changes that were not saved.

> [!NOTE]
> - As long as a built-in module has not been renamed, its name is shown in the interface language, just as on the "Entry sheets" page (for example "Self-PR"); field names inside modules ("Title", "Text", "Summary", "Details") also follow the interface language.
> - "Basic information", "Education" and "Qualifications and awards" are not shown here. They are the same for every company; edit them on the "Entry sheets" page.
> - If the "Other content" section of the "Entry sheets" page has no modules at all, this shows "The ES has no "Other content" fields yet. Add them on the ES page first.".
> - You cannot rename modules or change their order here; the names and order of shared modules follow the "Entry sheets" page.

### 14-10. Comparing with the base version and restoring

Once a company version is created, it and the base version are independent of each other. When you want to see what the base version says now, or restore a field to the base version's content:

1. Click **Compare with base** at the top right of a shared module card.
2. Under each field of this card, a gray area titled "Base version" appears, showing the **current** text of that field in the base version. If that field is empty in the base version, it shows "(empty in the base version)".

   ![After clicking Compare with base, the current text of the base version is shown](images/guide/ch14-show-base.png)

3. If the field has content in the base version and it differs from what you have written now, **Replace with base** appears at the top right of the gray area. Click it, and the field's text is immediately replaced with the base version's text and saved automatically.
4. When you are done, click **Hide base** to hide the comparison area.

> [!WARNING]
> "Replace with base" has no confirmation; once clicked, the field's previous text is replaced immediately and cannot be undone. Before overwriting, make sure you no longer need the previous content, or copy it somewhere else first.

- The comparison area shows the base version as it was read when you opened the "ES" tab. If you have just changed the base version in another browser tab, reload the page before comparing.
- Modules for this company only have no counterpart in the base version, so they have no "Compare with base" button.

### 14-11. Adding and deleting modules for this company only

Some questions are asked by only one company (for example "Why did you choose our XX business?"); you can add them to that company only:

1. At the very bottom of the company version editor, click the dashed box **+ Add module**.

   ![Adding a module for this company only in a company version](images/guide/ch14-own-card-add.png)

2. Type the name in the input box that appears (hint "Name", up to 100 characters), then click **Add** or press Enter. Click **Cancel** or press Esc to give up. If the name is empty, "Please enter a name" appears at the bottom right.
3. The new module appears in the list with a "This company only" tag after its name, and contains one long text field, "Text".

   ![The newly added module for this company only](images/guide/ch14-own-card-result.png)

A module for this company only appears only in this company's "ES" tab; it does not appear on the "Entry sheets" page or in other companies' versions.

To delete a module for this company only:

1. Click **Delete** at the top right of the module.
2. A confirmation "Delete module" appears, saying "Delete "module name"? This field belongs to this company only; what is written in it is deleted too.".

   ![Confirmation before deleting a module for this company only](images/guide/ch14-own-card-delete.png)

3. Click **Delete** to confirm, or **Cancel** to give up.

> [!NOTE]
> Shared modules cannot be deleted here. To delete a shared module, do it on the "Entry sheets" page; note that this deletes that field from every company version as well.

### 14-12. Rewriting for a company with AI

In a company version, every text field in a module card (Title, Text, Summary, Details) has an **✨ AI write** button to the right of its label (hovering shows "Rewrite your base version to fit this company and position"). The AI takes the text of this field in the base version as its draft and rewrites it into a version aimed at this company and position. The "Text" field of a module for this company only also has this button; since it has no draft in the base version, the AI writes it from the module name and your other material.

Before you start:

- The AI must be set up; see [6-6 AI model](#6-6-ai-model).
- Not required, but strongly recommended: the base version is fairly complete, and this company has already been researched (see [10-2 Company research](#10-2-company-research)). The more material there is, the better the rewrite fits this company.

Steps:

1. Click **✨ AI write** to the right of the field you want to rewrite. A panel with a dashed border opens below the field.

   ![The panel that opens after clicking ✨ AI write](images/guide/ch14-ai-panel.png)

2. The panel has an input box "✨ Tell the AI what to change (optional)", with the gray hint "e.g. stress the data work in my research and tie it to their AI business; sound more eager. Ctrl+Enter to generate". Write here anything you want the AI to focus on, the tone, or whether to make it shorter or longer (up to 1,000 characters); leave it empty if you have nothing special in mind.
3. Click **Generate**, or press Ctrl + Enter in the input box. The button turns into a spinning "Writing…", and none of the panel's buttons can be clicked meanwhile.

   ![AI writing in progress](images/guide/ch14-ai-busy.png)

4. When it is done, "AI suggestion" and its character count appear in the panel, followed by the Japanese text the AI wrote. At this point the original content of the input box **has not been changed yet**.

   ![The suggestion from the AI](images/guide/ch14-ai-suggestion.png)

5. Choose based on the result:
   - **Use it**: replaces the field's content with the AI's suggestion and saves it automatically; the panel closes.
   - **Regenerate**: generates again with the current instructions; the new suggestion replaces the old one in the panel (if this generation fails, the old suggestion is kept). You can edit the instructions above before clicking.
   - **Discard**: closes the panel and leaves the field as it was.

To cancel before generating, click **Cancel**; clicking **✨ AI write** again also closes the panel. When the panel closes, a suggestion you have not used is lost, but the instructions you wrote are kept and are still there the next time you open the panel (they are cleared when you reload the page).

The material the AI uses when writing:

| Material | Description |
|---|---|
| The text of this field in the base version | Used as the draft for the rewrite: it keeps the experiences, examples and main claims, and adjusts the angle, emphasis and wording. If this field is empty in the base version (or this is a module for this company only), the AI writes from the field name and your other material. |
| The other fields of the base version | Used as your personal profile, including school, education and the other modules. Your full name, mobile phone, email address and date of birth are **not** sent to the AI. |
| What this field currently says | If you have already edited it in the company version, the AI tries to keep the sensible parts of your edits. This includes text you have just typed that has not finished saving. |
| The other fields in the same card | For example, it looks at the text when writing the title, and at the title when writing the text. |
| This company's job posting | The position information saved in the offer. |
| This company's research result | Company overview, business, strengths, hiring information, etc. If the company has not been researched, this part is missing. |
| What you wrote in this offer's "Notes" | Up to the first 3,000 characters. |
| Your instructions | Take priority over the general rules above. |

What the results are like:

- **Always written in Japanese**, regardless of the interface language and the AI output language setting.
- The style follows the base version (if the base version uses the plain "である" style, so does the result; if it uses the polite "です・ます" style, so does the result); without a base version, it uses "です・ます".
- Length: for long text fields, close to the length of this field in the base version (within about 10% either way), or about 400 characters when the base version is empty; for short text fields such as "Title", a short title of 30 characters or less. These are what the AI is asked to do; the actual length may differ. If you want a different length, say so in the instructions (for example "300 字以内", within 300 characters).
- The AI is told to use only experiences and facts already in your material, and not to make up experiences, numbers, qualifications or awards.

> [!IMPORTANT]
> The AI's suggestion is only a draft. Read it through yourself before and after using it, and check that the experiences, numbers and company information in it are true and that the length meets the company form's requirements.

When it fails (always shown as a message at the bottom right; the field's content is not changed):

| Message | Cause and what to do |
|---|---|
| "DeepSeek API key is not set. Enter it on the Settings page, or set the DEEPSEEK_API_KEY environment variable." | The AI is not set up yet. See [6-6 AI model](#6-6-ai-model). |
| "Not signed in to …. Sign in on the Settings page, or pick another AI." | The chosen AI needs a sign-in but you have not signed in. See [6-6 AI model](#6-6-ai-model). |
| "The AI returned nothing. Please try again" | The AI did not write anything this time; click **Generate** again. |
| Other errors that name the AI (such as "Cannot reach …", "… returned …", "The … sign-in has expired. Sign in again on the Settings page.") | A problem with the network, the AI service or the sign-in. Deal with it as the message says and try again. |

![Message at the bottom right when AI writing fails](images/guide/ch14-ai-error.png)

> [!NOTE]
> The "Entry sheets" page (base version) has no "AI write" button, and neither do the fields of education cards. AI writing is only for the modules in company versions.

### 14-13. Deleting and re-creating a company version

1. At the top of the company version editor, click the red **Delete this version**.
2. A confirmation "Delete this company's ES" appears, saying "Delete "version name"? Its text and its own fields are deleted; the base version is not affected. This cannot be undone.".

   ![Confirmation before deleting a company version](images/guide/ch14-delete-version-confirm.png)

3. Click **Delete** to confirm, or **Cancel** to give up.

After deletion:

- Everything written in this company's version, its modules for this company only, its status and its deadline are all deleted and cannot be recovered. The matching "ES deadline" mark in the calendar disappears as well.
- The base version and other companies' versions are not affected.
- The "ES" tab returns to the initial "Prepare an ES for this company" screen. Click **Create from the base** again, and a new version is created from the base version as it is **now**. Use this when you want a company's ES to start over from the base version as a whole.

### 14-14. Things to keep in mind

- **No history**: each field keeps only its current text; there is no change history and no undo (in an input box you can undo what you just typed with the browser's own Ctrl + Z, but not after you leave the page). Before a major rewrite, copy the original somewhere else.
- **Changing the base version does not change company versions**: after you edit the base version, existing company versions are not updated automatically. To bring them in line, go to that company's "ES" tab and overwrite field by field with "Compare with base", or delete it and create it again.
- **Deleting a shared card affects every version**: deleting an education card or a module card on the "Entry sheets" page also deletes the matching content in every company version.
- **Deleting an offer also deletes its company version**: when you delete an offer, this company's version (together with its modules for this company only) is deleted with it, and the matching "ES deadline" mark on the calendar disappears as well; the base version is not affected. If you want to keep a copy of the content, copy it out before deleting the offer.
- **Do not edit the same field in two windows at once**: each field keeps whatever was saved last, and the old content in the other window does not refresh by itself.
- **Write the content in Japanese**: field names in the interface follow the interface language, but the ES content is for the company to read, and AI-written content is always in Japanese too.
- **Where the data is kept**: ES content is stored on your computer like all other data; see [16-1 Where the data is stored](#16-1-where-the-data-is-stored).

---

## 15. Questions to ask

"Questions to ask" is where you prepare the questions you will ask the company when, at the end of a casual talk or an interview, you are asked "何か質問はありますか？" (Do you have any questions for us?), known in Japanese as "逆質問" (reverse questions). You can organize the questions by category, keep general questions you can ask any company apart from questions for one particular company, and have the AI write questions for a company based on its research result.

### 15-1. How to open it

There are two ways in:

- Click **Questions to ask** in the left menu: all questions are shown.

  ![Questions to ask in the left menu](images/guide/ch15-nav-questions.png)

- On an offer's detail page, click the **Prepare questions** button at the top right of the page: it goes straight to the "prepare for this company" view (general questions + this company's questions). If the company already has questions of its own, the button shows how many.

  ![The Prepare questions button on the offer detail page](images/guide/ch15-offer-prepare-button.png)

### 15-2. Page layout

From top to bottom, the page has:

1. **Two buttons at the top right**: **Load suggestions** and **+ Add question**.
2. **Toolbar**:
   - Scope drop-down: chooses which questions to show (see [Viewing by scope: general questions and company questions](#15-7-viewing-by-scope-general-questions-and-company-questions)).
   - Search box: hint "Search questions and notes…".
   - "All" / "★ Key" toggle.
   - The count at the far right, such as "12 question(s)", is the number of questions shown under the current filters.
3. **Company bar** (only when a company is chosen in the scope drop-down): shows "General questions + those for "company name"", the link **Open the offer ↗** (jumps to this company's offer detail page) and the button **✦ Generate from research**.
4. **Question list**: split into cards by category. Each card's heading is the category name, followed by the number of questions currently shown in that category, and there is a **+** button on the right (hovering shows "Add to this category"). Questions without a category go into the "Uncategorized" card, which always comes last.

![Layout of the Questions to ask page](images/guide/ch15-page-overview.png)

Each question takes one row; from left to right:

| Position | Content |
|---|---|
| Far left | Star: "☆" marks a normal question, "★" a key question. Click to toggle; saved immediately. Hovering shows "Mark as key" or "Unmark". |
| Middle | The question text; if there are notes, they are shown in smaller type below the question. The text of key questions is slightly bolder. |
| Company tag on the right | Only company questions have it; it shows the company name. Click it to jump to that company's offer detail page. General questions have no such tag. |
| Three small buttons at the far right | Shown only when the mouse is over the row (always shown when the window is very narrow): "⧉" copy the question, "✎" edit, "✕" delete. |

![The parts of a question row](images/guide/ch15-question-row.png)

When the list is empty or nothing matches:

- While the questions are still loading, it shows "Loading…".
- When there are no questions at all, it shows "No questions yet" and "Load a set of suggested questions first, then adapt them to yourself", with a **Load suggestions** button below.
- When there are questions but none match the filters, it shows "No questions match".

![The page when there are no questions yet](images/guide/ch15-empty.png)

### 15-3. General questions and company questions

Every question has a "For" property:

- **General questions**: "For" is "General (any company)"; they can be asked to any company.
- **Company questions**: "For" is set to one particular company; they only appear when you prepare for that company, and carry a company name tag in the list.

You can change whether a question is general or for one company at any time by editing "For".

> [!NOTE]
> "For" lists each of your offers, sorted by company name and showing only the company name. If one company has several offers, you will see several options with the same name, each matching one offer. When you delete an offer, the company questions that belong to it are deleted with it; general questions are not affected.

### 15-4. Loading suggested questions

The app comes with 28 common questions that you can add to the list with one click and then adapt to yourself.

1. Click **Load suggestions** at the top right (when the list is empty, the same button is also in the middle of the page).
2. "Added 28 suggested question(s)" appears at the bottom right (the number is how many were actually added this time), and the questions appear in the list by category.

   ![The list after loading suggestions](images/guide/ch15-suggested-loaded.png)

What the suggestions cover:

| Category | Count | Roughly about |
|---|---|---|
| The work | 4 | A new hire's typical day, the first work you would be given, how the team is made up, the moment the interviewer found most rewarding |
| Placement & career | 3 | How placement is decided, career paths, transfers and job rotation |
| Training & growth | 3 | New-hire training and mentoring, support for qualifications and learning, what successful young employees have in common |
| Tech & dev environment | 4 | Languages and tools used, code review and testing, how technologies are chosen, technical debt |
| Team & ways of working | 3 | How the team communicates, the company atmosphere, how much remote and flexible work is actually used |
| Evaluation & policies | 2 | Evaluation criteria and promotion, busy periods and overtime |
| International employees | 4 | How many employees from abroad there are and in which roles, visa support, Japanese and English requirements, long leave to visit home |
| Business & future | 3 | Priorities for the next 3 to 5 years, strengths over competitors, the team's current challenges |
| Closing questions | 2 | What to prepare before joining, asking them to point out your weak points |

Characteristics:

- The question text is always in **Japanese** (since you will ask it in Japanese at the interview), so you can use it as is.
- Each question comes with a note explaining why to ask it, what you want to find out and when it is a good time to ask. Category names and notes follow the "AI output language" setting (see [6-2 General](#6-2-general)), not the interface language; the table above shows the category names when the "AI output language" is English.
- All loaded questions are general questions, and none of them is starred.
- Some questions contain the placeholder "〇〇"; before using them, replace it with the other person's name or specific details you looked up in advance.

Clicking it again is safe: the app decides whether a question already exists by its text (it must match exactly), and only adds the suggestions that are not in the list yet. It never creates duplicates and never changes existing questions. When all of them already exist, it shows "All suggested questions are already in the list".

> [!NOTE]
> If you delete one of the suggested questions or change its text, clicking "Load suggestions" again adds the original back.

### 15-5. Adding a question

1. Click **+ Add question** at the top right. A form card with a highlighted border appears above the list, with the cursor in the "Question" field.
   - You can also click the **+** to the right of a category card's heading; the form then opens with "Category" already set to that category.

   ![The form for adding a question](images/guide/ch15-add-form.png)

2. Fill in the form:

   | Field | Required? | Description |
   |---|---|---|
   | Category | Optional | Type a new category name freely (up to 50 characters), or click the input box and pick a category you have already used from the drop-down list; the list shows 7 items at a time, and since the suggested questions have 9 categories, scroll inside the list to see the rest. Typing filters the list by what you type. Questions left without a category go into "Uncategorized". |
   | For | Preselected | "General (any company)" or one company. In the "All questions" or "General questions only" view it defaults to "General (any company)"; in a company's view it defaults to that company. |
   | Question | **Required** (marked *) | The question to ask the company; hint "What you want to ask the company". Up to 1,000 characters; line breaks are allowed. |
   | Notes | Optional | Hint "Why ask it, what to check, their answer…". Up to 5,000 characters; line breaks are allowed. |
   | ★ Key | Optional | If ticked, the question is starred as soon as it is created. |

   ![Picking a category you have already used](images/guide/ch15-add-form-category.png)

3. Click **Save**, or press Ctrl + Enter in the "Question" or "Notes" field. "Saved" appears at the bottom right, the form closes, and the new question appears at the end of its category.

   ![After saving, the new question appears at the end of its category](images/guide/ch15-add-saved.png)

- Click **Cancel** to close the form without saving.
- If you click "Save" with the "Question" field empty, "Please enter the question" appears at the bottom right and the form stays open.
- Leading and trailing spaces and blank lines are removed automatically when saving.
- If the text exceeds a limit in the table above, it cannot be saved: an error message appears at the bottom right and the form stays open; shorten the text and save again.
- Only one form can be open at a time. If you click edit on another question or another "+" while a form is open, anything not yet saved in the current form is lost.

> [!TIP]
> Categories do not need to be created in advance: type a new name in the "Category" field and save, and the category appears. When all questions in a category have been deleted or moved to other categories, the category disappears by itself.

### 15-6. Editing, marking as key, copying and deleting

#### Editing

1. Move the mouse over the question's row and click **✎** on the right (hovering shows "Edit"), or simply **double-click** the question text.
2. The row turns into a form in place, with the same fields as when adding a question; you can change the category, For, question, notes and key mark.

   ![Editing a question where it is](images/guide/ch15-edit-inline.png)

3. Click **Save** (or press Ctrl + Enter) to save, and "Saved" appears; click **Cancel** to discard the changes.

A question whose category you changed moves to the new category card; changing "For" switches it between a general question and a company question.

#### Marking as key

Click the "☆" to the left of a question; it becomes "★" and the question text becomes slightly bolder. Click again to remove it. No form needs to be opened, and it is saved immediately. Click **★ Key** in the toolbar to show only key questions, which makes it easy to go over the ones you most want to ask just before an interview.

![Showing only key questions](images/guide/ch15-starred-filter.png)

#### Copying

Click **⧉** to the right of a question (hovering shows "Copy question"); the question text is copied to the clipboard and "Copied" appears. Only the question text is copied, not the notes or category.

![Copying the question text](images/guide/ch15-copied.png)

#### Deleting

1. Click **✕** to the right of a question (hovering shows "Delete").
2. A confirmation "Delete question" appears, saying "Delete this question?".

   ![Confirmation before deleting a question](images/guide/ch15-delete-confirm.png)

3. Click **Delete** to confirm, and "Deleted" appears; click **Cancel** to give up.

A deleted question cannot be recovered.

### 15-7. Viewing by scope: general questions and company questions

The scope drop-down at the far left of the toolbar decides which questions the list shows:

| Option | Questions shown |
|---|---|
| "All questions" | Every question: general questions plus the questions for every company. This is the default when you come from the left menu. |
| "General questions only" | Only general questions. |
| A company name under "Prepare for a company" | General questions plus this company's questions; other companies' questions are hidden. This is the view for preparing for a company before an interview. |

![The scope drop-down](images/guide/ch15-scope-select.png)

After you choose a company:

- The company bar appears below the toolbar, showing "General questions + those for "company name"".
- When you click **+ Add question** or a category's **+**, "For" defaults to this company.
- You can use **✦ Generate from research**.
- The current choice is kept in the browser's address bar, so it stays after you reload the page.

![The view after choosing a company](images/guide/ch15-scope-company.png)

"Prepare for a company" lists all your offers (sorted by company name). When you have no offers yet, the drop-down has only the first two options.

### 15-8. Searching and filtering

- **Search box**: the list filters as you type, showing only questions whose text, notes, category name or company name contains what you typed. English letters are matched regardless of case. Clear the search box to show everything again.
- **"All" / "★ Key"**: click "★ Key" to show only starred questions, and "All" to go back.
- Scope, search and key filters all apply at the same time. The "… question(s)" on the right of the toolbar and the numbers after each category heading only count the questions currently shown.
- Categories left with no questions after filtering are not shown.

![Searching questions](images/guide/ch15-search.png)

![The page when no questions match](images/guide/ch15-no-match.png)

### 15-9. The order of questions

- Category cards are ordered by when the first question in each category was added; "Uncategorized" always comes last.
- Within a category, questions are in the order they were added, with new ones at the end.
- You cannot reorder them by dragging. To make some questions stand out, mark them with "★ Key" and view them with the "★ Key" filter.

### 15-10. Generating company questions from research with AI

The AI can read a company's research result and write questions for that company about its risks, information it has not made public, its business and technical direction, and so on, for you to choose from.

Before you start:

- The AI must be set up; see [6-6 AI model](#6-6-ai-model).
- The company must already have a research result; see [10-2 Company research](#10-2-company-research). (If there is no research result but the company already has AI analysis results for messages or mail, or video analysis results, you can still generate, just with less material to go on.)

Steps:

1. Choose this company under "Prepare for a company" in the scope drop-down, or click **Prepare questions** on this company's offer detail page.
2. Click **✦ Generate from research** on the right of the company bar. The button changes to "Generating… this can take a minute or two" and cannot be clicked again; please wait.

   ![AI generating questions](images/guide/ch15-generate-busy.png)

3. When it is done, a window "Questions for "company name" from its research" opens, with the text "Tick the ones to add. They are added as questions for this company only, and you can edit them later.". It lists the candidate questions, each with a category tag, the question text in Japanese and a note.

   ![Candidate questions generated by the AI](images/guide/ch15-generate-dialog.png)

4. All candidates are ticked by default. Untick the ones you do not want (an unticked one fades).

   ![Unticking questions you do not want](images/guide/ch15-generate-unpick.png)

5. Click **Add selected (N)** (N is the number ticked). "Added N question(s)" appears at the bottom right, the window closes, and the questions appear in the list as this company's questions.

   ![The company questions after adding](images/guide/ch15-generate-added.png)

Details and rules:

| Item | Description |
|---|---|
| Number | The AI is asked for 8 candidates each time. Any that exactly match the text of an existing question are removed automatically, so you may get fewer than 8. |
| Language | The question text is always polite Japanese that you can say as is in an interview. Notes and category names use the language set as the "AI output language". |
| Category | The AI first tries to pick the best fit from the 9 categories of the suggested questions; if none fits, it may write a new category name. |
| Notes | Explain why to ask (which point of the research it relates to), what you want to find out, and what to listen for in the answer. For sensitive topics such as pay, overtime and turnover, it tells you at which stage they are best asked. |
| Does it overwrite existing questions? | **No.** Generating only gives candidates; it never changes or deletes existing questions. The AI also looks at your existing general questions and this company's questions to avoid duplicates. |
| When is it saved? | Only after you click "Add selected" are the ticked questions saved. Until then, the candidates exist only in the window. |
| Material the AI uses | This company's research result (overview, business, finances, reputation, whether it is dispatch / SES, hiring information, strengths, risks, points worth checking, etc.), the AI analysis summaries of messages and mail (including their "Waiting on them" items), the analysis of company videos (information sessions, etc.), the offer's position name, and the existing questions. |

Other actions in the window:

- **Generate again**: has the AI write another batch. The button changes to "Generating… this can take a minute or two"; when it is done, the new candidates **replace** the ones currently in the window and are all ticked again. If you want to keep some questions from the current batch, click "Add selected" to add them first, then generate again. If the AI produces no new questions this time, the window closes with "No new questions were generated"; if this generation fails, the previous candidates stay in the window.
- When nothing is ticked, the "Add selected" button cannot be clicked.
- Closing the window directly (clicking **✕** at the top right, clicking outside the window or pressing Esc, without clicking "Add selected") discards this batch and saves nothing.

Once added, these questions are exactly like company questions you added by hand: you can edit, mark as key, copy and delete them, and you can also change "For" to "General (any company)".

Failures and special cases (all shown as messages at the bottom right):

| Message or symptom | Cause and what to do |
|---|---|
| "This company has not been researched yet. Run it first on the "Company research" tab of the offer." | This company has neither a research result nor any other AI analysis result. Click **Open the offer ↗**, run the research on the "Company research" tab first, then come back and generate. |
| "DeepSeek API key is not set. Enter it on the Settings page, or set the DEEPSEEK_API_KEY environment variable." | The AI is not set up yet. See [6-6 AI model](#6-6-ai-model). |
| "Not signed in to …. Sign in on the Settings page, or pick another AI." | The chosen AI is not signed in yet. See [6-6 AI model](#6-6-ai-model). |
| "No new questions were generated" | All the questions the AI gave duplicate existing ones, or it gave no valid questions. Try again a little later. |
| You switched to another company in the scope drop-down while waiting | The result of this generation is discarded and no window opens. Do not switch companies while waiting. |
| You cannot see the "✦ Generate from research" button | No specific company is chosen in the scope drop-down yet. The "All questions" and "General questions only" views have no such button. |

![Message when there is no research result](images/guide/ch15-generate-no-report.png)

> [!TIP]
> The company research report itself also has a section "Questions to ask in the interview", listing the points the AI suggested you check while researching; you can look at it alongside. See [10-2 Company research](#10-2-company-research).

### 15-11. Recording their answers

The app has no dedicated "answer" field. If you want to note down how they answered after an interview, edit the question and write the answer in the **Notes** field (the notes hint "Why ask it, what to check, their answer…" means exactly that). Notes can be up to 5,000 characters, and line breaks are allowed.

![Recording their answer in the Notes](images/guide/ch15-answer-in-note.png)

> [!TIP]
> The notes of a general question are shared by all companies. If you want to record each company's answer to the same question separately, add a company question with the same text for that company and write the answer in its notes.

### 15-12. Things to keep in mind

- Questions take effect as soon as they are saved; there is no trash, and deleted questions cannot be recovered.
- When you delete an offer, the company questions that belong to it are deleted with it.
- The text of suggested and AI-generated questions is in Japanese; questions you add yourself can be in any language, but if you will ask them in Japanese at the interview, it is best to write them in Japanese from the start.
- AI-generated questions are based on the research result, which may contain mistakes. Check the facts mentioned in the questions yourself before the interview.
- The copy feature needs the browser to allow clipboard access. It works when you open the app at `http://localhost:10010` as described in this guide.

---

## 16. Where data is stored and backups

### 16-1. Where the data is stored

All your data is kept only on your own computer, all together in one folder named `data`.

Its location is `backend/data/` inside the app folder.

This folder is created automatically the first time the app starts. Updating the app does not touch it.

> [!NOTE]
> If you set the environment variable `OFFER_DB` when starting (see [3-5 Optional environment variables](#3-5-optional-environment-variables)), the database `offers.db` and the three folders `images/`, `logos/` and `outbox_files/` are stored at the location you specified instead, while the other files stay in `backend/data/`. In that case, include both places when backing up, moving or resetting as described in this chapter.

### 16-2. What is in the data folder

Most of the files and folders below only appear once you use the matching feature; features you have never used have no entries.

| Name | Content | What happens if you delete it |
|---|---|---|
| `offers.db` | **The database, the most important file.** Offers, messages, mail, schedules, ES, questions to ask, company research reports, AI analysis results, and everything on the "Settings" page (including saved account passwords, API keys, and ChatGPT and calendar sign-in information) are all here. | All data and settings are lost, and the app returns to a brand-new state. |
| `images/` | The images, videos and audio files you uploaded on offer detail pages. | The uploaded files are lost (the records in the database remain, but cannot be opened). |
| `logos/` | Thumbnails of company logos. | No harm; they are fetched again later. |
| `outbox_files/` | Attachments of mail waiting to be sent, kept here until sent. | Mail not yet sent will be missing its attachments. |
| `offerbox_profile/`, `techoffer_profile/` | The profile of the dedicated Chrome used for syncing, which holds your OfferBox / TechOffer sign-in state. | No harm; you need to sign in to the site again on the next sync (if you saved the account and password in "Settings", it signs in automatically). |
| `whisper/` | The speech recognition model for video / audio analysis, downloaded automatically the first time you use that feature. | No harm; it is downloaded again next time. |
| `search_cache/` | A cache of web search results from company research and so on (one small file per search, valid for 24 hours), used to avoid repeating the same search within a short time. | No harm. |
| `offerbox_sync.log`, `techoffer_sync.log` | Sync logs. Look here for the cause when a sync fails. | No harm. |
| `offerbox_action.log`, `techoffer_action.log` | Logs of acting on offers on the site (approve / decline). | No harm. |
| `offerbox_reply.log`, `techoffer_reply.log` | Logs of sending replies to the site. | No harm. |
| `offerbox_action_failed.png`, `offerbox_reply_failed.png`, `techoffer_action_failed.png`, `techoffer_reply_failed.png` | Screenshots of the web page taken automatically when an action on the site (`action`) or sending a reply (`reply`) failed, for finding the cause. | No harm. |
| `offerbox_known.json`, `techoffer_known.json` | Temporary records used during sync (what has already been imported), regenerated at the start of each sync. | No harm. |

- Each log file keeps only the **latest** run; it is overwritten on the next run.
- While the app is running, an `offers.db-journal` may briefly appear next to `offers.db`. This is a temporary file the database uses while writing; leave it alone.

> [!TIP]
> Log files (`.log`) can be opened directly with Notepad (Windows) or TextEdit (macOS). When asking someone for help, attaching the relevant log and `_failed.png` screenshot is very helpful, but look through them before sending, as they may contain personal information such as company names.

Besides the `data` folder, a few preferences are **kept only in the browser** and do not move with the `data` folder: the interface language, whether the sidebar is collapsed, the view you last used on the "Calendar" page, new-version notices you have clicked "Later" on, and schedules you have already been reminded of. If you switch browsers or clear the browser data, they go back to their defaults; your data is not affected.

### 16-3. Backing up

1. Quit the app (see [3-3 Quitting](#3-3-quitting)). **Always quit first**: copying while it runs may leave the database copy incomplete.
2. Copy the whole `data` folder somewhere else (for example an external drive). It is a good idea to put the date in the folder name, such as `data-backup-2026-12-10`.

3. Start the app again and carry on.

For a minimal backup, copy at least `offers.db` and `images/`.

> [!IMPORTANT]
> The app does not make backups by itself. Make one by hand at important moments (for example before a big clean-up or an update).

### 16-4. Restoring from a backup

1. Quit the app.
2. Rename the current `data` folder to keep it as a safety net (for example `data-old`).
3. Copy the backup folder back into `backend/` and rename it back to `data`.

4. Start the app, and once you have confirmed the data is correct, delete `data-old`.

### 16-5. Moving to another computer or folder

1. Quit the app at the old location and copy out the whole `data` folder as described above.
2. On the new computer (or in the new folder), set up the app as in [2-3 Getting the app](#2-3-getting-the-app). **Do not start it yet**; if you already have, quit it and delete the `data` folder that was created automatically at the new location.
3. Put the copied `data` folder into the `backend/` folder at the new location.

4. Start the app. Your offers, mail, schedules and all settings appear as they were, and the "Welcome" screen does not appear again.

Things you may need to redo after moving:

- The interface language is kept in the browser. The first time the browser on the new computer opens the app, the interface is shown in the "AI output language"; to change it, choose again under "Interface language" in "Settings" → "General".
- If a site asks you to sign in during sync, sign in once more (if you saved the account and password in "Settings", it signs in automatically; otherwise sign in by hand in the Chrome window that opens).

### 16-6. Resetting (clearing all data)

> [!CAUTION]
> The steps below delete all offers, mail, schedules, ES and all settings, and cannot be undone. Make a backup first.

1. Quit the app.
2. Delete the `data` folder (or rename it to keep it as a backup).
3. Start the app. It creates a new empty `data` folder automatically, and when you open the page the "Welcome" screen appears again (see [Chapter 4 First-run setup](#4-first-run-setup)).

   ![After a reset the first-run setup screen appears again](images/guide/ch16-reset-setup.png)

To reset only part of it:

| What you want | How (quit the app first in every case) |
|---|---|
| Make the sync Chrome forget its site sign-ins | Delete `offerbox_profile/` or `techoffer_profile/` in `data` |
| Free up disk space | Delete `whisper/` (the speech recognition model, about 75 MB to 1.6 GB depending on the chosen model) and `search_cache/`; they are recreated when needed |
| Reinstall the runtime environment (when startup fails) | Delete `.venv/`, `.tools/` and `frontend/node_modules/` in the app folder, then run the start script. These three folders contain none of your data |

### 16-7. Privacy notes

> [!CAUTION]
> Job site passwords, the Gmail app password, API keys and the like are all stored in **plain text** (unencrypted) in `offers.db`, and are also shown as they are on the "Settings" page. Therefore:
> - Do not send the `data` folder or `offers.db` to anyone, share them via a public cloud-storage link, or publish them online.
> - Do not save passwords on a computer you share with others.
> - Backups contain the same content; keep them as carefully as you would a password.

Although the data is stored only on your computer, when you use the features below, the related content is sent to the corresponding external service:

| Sent to | What is sent | When |
|---|---|---|
| The AI you chose (DeepSeek or ChatGPT) | Search content and the content of pages read during company research, the messages and mail involved in AI analysis and reply drafting, video transcripts, etc. | When you use AI features |
| Websites found during company research | No personal data is sent; these pages are only read | When you research a company |
| Gmail | Your email address and app password (for signing in), and the mail you write | When you set up and use the mail feature |
| Google Calendar / iCloud Calendar | Your schedules | When you set up and use calendar sync |
| Slack | The sender, subject and opening of new mail, the opening of new site messages, and the company, title, time, place and meeting link of schedules | When Slack is connected and the notification is turned on |
| OfferBox / TechOffer | Your account and password (for signing in), and the replies and actions you send | When you sync or act on the site |
| GitHub | No personal data is sent; updates are only downloaded | When you check for and install updates |

Features you have not set up or used send nothing out. Speech recognition (turning video into text) runs on your own computer, and the video file itself is not uploaded; only the first use needs an internet connection to download the recognition model.

---

## 17. Frequently asked questions (FAQ)

Grouped by feature. In each row, the left side is what you see, and the right side is the cause and what to do.

### 17-1. Starting and updating

| Symptom | Cause and what to do |
|---|---|
| Downloading Python / Node.js fails at startup (the window shows `[ERROR] Download failed. Check the network and start again.` or similar) | Check your network and start again. You can also install Python 3.10 or later and Node.js 20.19 or later (20.x) or 22.12 or later yourself; the start script will use them directly. |
| <http://localhost:10010> does not open in the browser | Make sure the startup window already shows `Frontend:  http://localhost:10010`. If not, look at the line starting with `[ERROR]` in the window and follow [3-2 If the app fails to start](#3-2-if-the-app-fails-to-start). |
| The page opens, but "Welcome" never appears, or "Cannot reach the backend: …" or "Failed to load: …" appears | The backend is not ready yet (the first start is slower). "Welcome" pops up automatically once the backend is ready; on other pages, wait a moment and reload. If it does not work for a long time, look at the error in the startup window. |
| The startup window shows `Port 10011 is held by ...` | Normal: the start script is cleaning up a backend that was not shut down properly last time. |
| The start window shows `[ERROR] Port 10010 is already in use: Offer Tracker is probably running already.` | The app is most likely already running, and the running app is not affected. Just open <http://localhost:10010> in the browser; if you want to restart, close the other start window first. If it is not Offer Tracker that is using the port, close the program using it and start again. |
| After updating yourself with `git pull`, startup complains about missing modules | The start script installs the backend components only when core components are missing, and the page components only when `frontend/node_modules` does not exist. From now on, use the update script or "Update" in the app; this time, delete `.venv` (and also `frontend/node_modules` if the page shows errors) and start again, and the start script reinstalls them. |
| The "Update" button is gray | The latest check result was "Up to date". Click "Check for updates" first. |
| "System" shows only a line of red text and no update button | The red text is "git was not found. Install Git to update from here" or "The app folder is not a git checkout (get it with git clone), so it cannot update itself": Git is not installed on the computer, or the app was not obtained with `git clone`. See [3-4 Updating the app](#3-4-updating-the-app). |
| Updating shows "These files have local changes, so the update cannot run (commit them or git stash first): …" | The app's program files have been modified. Revert the changes, or run `git stash`, then update. |
| "System" shows "There are N local commits that are not on GitHub; the update cannot run" | There are commits you made yourself locally that diverge from the remote, and updating only supports fast-forward. Sort it out with git yourself (push, rebase or undo those commits), then update. |
| Checking for updates shows "The current branch has no remote branch to pull from" | The git branch you are on has no matching remote branch. Switch back to a branch with a remote (e.g. `git checkout main`) and check again. |
| "System" shows "Checking for updates failed at …: …", or "The update timed out. Check the network and try again" appears | Usually GitHub cannot be reached. Check your network and click "Check for updates" to try again; when the automatic check fails, it tries again in the next cycle. |
| "The code was updated, but installing dependencies (pip) failed: …" or "… (npm) failed: …" appears | The program files have been updated, but the new components were not installed, and neither the update script nor the start script installs them for you. Close the app and install them by hand in the app folder: if pip failed, run `.venv\Scripts\python.exe -m pip install -r backend/requirements.txt` (Windows) or `.venv/bin/python -m pip install -r backend/requirements.txt` (macOS); if npm failed, go into the `frontend` folder and run `npm install`. Then run the start script again. |
| After updating, "The backend did not restart by itself. Close the app and run the start script again" or "The code was updated, but the backend must be restarted: close the app and run the start script again" appears | Quit the app and run the start script again. |
| "System" shows "The backend was not started by the start script, so the app has to be restarted by hand after an update" | The backend was not started with `windows-start.bat` / `mac-start.sh`, so it cannot restart automatically after an update. Restart the app yourself after the update, or start it with the start script instead. |
| "Frontend dependencies changed. If the page looks wrong, run the start script again" appears | The update brought new page components. If the page looks fine, there is nothing to do; if it looks wrong, quit the app and run the start script again. |
| I clicked "Later", but the "↑" on "Settings" is still there | Normal. "Later" only hides the notice in the sidebar; the "↑" goes away once the update is done. |
| With "Automatic updates" set to "Install", a sync or AI analysis was cut off midway | "Install" checks on the cycle chosen in the drop-down list, and when a new version is found it is installed immediately and the backend restarts. If that bothers you, switch to "Notify only" and update by hand at a time you choose. |
| The "Notify only" / "Install" buttons are missing from the "Automatic updates" row | The drop-down list is "Off": choose a check interval first and the buttons appear. |
| Phones or other devices on the same Wi-Fi cannot open my app | By default only the computer running the app may open it. Turn on "Allow other devices" in Settings → System and open the address shown there; see [3-6 Security notes](#3-6-security-notes). |

### 17-2. First-run setup and the interface

| Symptom | Cause and what to do |
|---|---|
| The "Welcome" screen is in Japanese and I cannot read it | If this browser has never saved an interface language, the screen appears in Japanese at first. Click "English", and the interface switches immediately. |
| I chose the wrong language | Change it under "Interface language" and "AI output language" in "Settings" → "General". |
| After switching browsers, the interface language changed or the sidebar is expanded again | These preferences are kept only in the browser; a browser where no interface language has been chosen first follows the "AI output language". Choose the interface language again in "Settings" → "General". |
| I changed the "AI output language", but earlier analyses and reports are still in the old language | It only applies to results generated from then on. For research, click "Re-run research"; AI analysis rereads everything on the next analysis (click "Redo all" if there are no new messages); for videos, click "↻ Analyze again". |
| I want to go through the first-run setup again | It cannot be reset inside the app; you can only clear the data, see [16-6 Resetting (clearing all data)](#16-6-resetting-clearing-all-data). |
| A form vanished while I was halfway through it | Clicking the dark area outside the form, the "✕" at the top right, or pressing Esc closes the pop-up directly. The new / edit offer form is not saved when closed this way. |

### 17-3. AI setup

| Symptom | Cause and what to do |
|---|---|
| The Settings page shows "This AI is not set up yet: sign in or enter an API key below", or elsewhere you see "DeepSeek API key is not set. …" or "Not signed in to ChatGPT. …" | Enter an API key, or sign in with ChatGPT, in "Settings" → "AI model". See [6-6 AI model](#6-6-ai-model). |
| Clicking "Sign in with ChatGPT" shows "Cannot start the ChatGPT sign-in: local ports 1455 / 1457 are in use (is a Codex sign-in still open?). Close it and try again" | Signing in uses port 1455 or 1457 on your computer. If another program's sign-in page (such as Codex) is open, close it and try again. |
| "Waiting for sign-in…" turned back into "Sign in with ChatGPT" by itself | The page waits for at most 10 minutes. Click "Sign in with ChatGPT" again. |
| "The ChatGPT sign-in has expired. Sign in again on the Settings page." appears | Go to "Settings" → "AI model" and click "Sign in with ChatGPT" to sign in again (when the sign-in expires, the app has already forgotten it, so the button is shown again). |
| Clicking "Sign in with ChatGPT" or "Connect Google Calendar" does nothing, and "The browser blocked the pop-up; allow it and try again" appears | Allow pop-ups for this page in the browser and try again. |
| After testing, "Test failed; see "Test result" for details" appears, with "Chat" ✓ but "Web search" ✗ | Features such as AI analysis work, but company research cannot run. Deal with the cause shown in "Test result". |
| The API key I entered has no effect, and below it says "(from the DEEPSEEK_API_KEY environment variable, which takes precedence over this setting)" | The environment variable takes priority over the Settings page. Remove the environment variable or change its value. |
| Errors with a number such as "DeepSeek returned 401: …", or "Cannot reach DeepSeek: …" | The former means the AI service refused the request: follow the explanation after the colon, and check that the API key is correct and the account still has credit; the latter means the network cannot connect. After fixing it, click "Test" in "Settings" → "AI model" to check. |
| "The … answer was cut off (it hit the output limit), even after a retry. …" appears | Switch to another model under "Model" in "Settings" → "AI model" (for DeepSeek, switch to a non-thinking model), or try again later. |

### 17-4. Syncing offers

| Symptom | Cause and what to do |
|---|---|
| No Chrome window appears after clicking "⟳ Sync now" | When both the account and password are saved in Settings, Chrome runs in the background and shows no window by design. The button changing to "⟳ Syncing…" means it is syncing; click it to see the progress. |
| "Auto login to OfferBox did not work. Check the account in the settings" appears (or TechOffer) | Correct the account and password. If you normally sign in with Google / LINE or need a verification code, clear the account and password in Settings and sync again; a window will open for you to sign in by hand. |
| "Login not completed (window closed or timed out)" appears | Signing in by hand has a 15-minute limit, and do not close the Chrome window used for syncing. Click "Retry". |
| "The sync process exited unexpectedly. See offerbox_sync.log for details" appears (or `techoffer_sync.log`) | Make sure Google Chrome is installed. The detailed cause is in `backend/data/<site name>_sync.log`. This log is cleared and rewritten on every sync, so copy it before retrying. |
| "A sync is already running" appears | A sync is already running for this site, or the app is sending a site message or handling an approve / decline on this site. Try again later. |
| "Read failed: …", "The Chrome window was closed" or "Timed out: could not read the TechOffer offer list" appears | The window was closed during sync, the network dropped, or the site's page did not load; nothing was saved this time. Do not close the Chrome window used for syncing, and click "Retry". |
| Scheduled sync does not run | Scheduled sync shows no window, so both the account and password must be saved in "Settings" → "Job sites", otherwise it will not start even when it is time; it also only runs while the app is running, and after you choose an interval, the first run happens one interval later. |
| After syncing, messages on the site have become read | Syncing has to open message or offer pages to read their content, so they may become read on the site. The unread marks in the app are calculated separately. |
| After syncing, the same company appears twice | Duplicates are detected only by "site + ID on the site". An offer added by hand and one that came from sync are not merged; delete one of them. |
| An offer I deleted came back after syncing | Offers still on the site are added again. If you do not want to see it, change its status to "Declined" or "Closed" instead of deleting it. |
| A reply deadline I changed was set back by sync | When the site has a reply deadline, the site's value wins and overwrites it on every sync. |
| I changed a status in the app, and now the app does not follow status changes on the site | Once you have changed the status by hand, the app no longer follows the site; also, the status only moves forward, never back. |
| An offer that came from sync has no monthly pay | Sync does not bring in the monthly pay. Fill it in by hand, or run company research: when it finds a monthly salary, it fills it into offers whose monthly pay is still empty. |

### 17-5. Offer list and details

| Symptom | Cause and what to do |
|---|---|
| I cannot find an offer in the Offer list | The list hides "Declined", "Rejected" and "Closed" by default. Change the status filter to "All". |
| The numbers in the overview do not match the number of rows in the list | Same as above; also, "Active" in the overview does not include "Accepted", while the list's default "Active" does. |
| The numbers in the overview do not change | The overview counts only once when the page opens. Switch pages or reload. |
| I clicked the wrong status and want to change it back | Only "In selection" and "On hold" can be switched back and forth. Other advances and the various ending statuses cannot be undone; you can only delete the offer and add it again. |
| I deleted a "Status change" from the progress log, but the status did not change back | Deleting a record only removes that line; it does not undo that action. |
| Saving an offer shows "Minimum monthly salary cannot be higher than the maximum" | The two monthly pay values are swapped; correct them and save again. |
| The notes I wrote were lost | Notes are **not** saved automatically ("Unsaved" is shown next to the heading). When done, click "Save" or press Ctrl + Enter before leaving the page. |
| I cannot find a save button in the schedule window | Schedules are saved automatically; shortly after a change, "Saved automatically" appears, and you can just close the window. |
| The schedule window shows "Please choose a company", "Please enter a start time", "Please enter the start time of day" or "The end cannot be before the start" | Nothing is saved automatically in this state. It is saved only after you fix what the message says. |
| I changed something casually in the "Add schedule" window and, without clicking save, ended up with an extra schedule | The window saves automatically: a schedule is created as soon as anything changes, and if the title is empty the type name is used as the title. Open that schedule and click "Delete". |
| Uploading shows "Images must be 20 MB or smaller", "Videos must be 4 GB or smaller", or "Only PNG / JPEG / GIF / WebP / BMP images, MP4 / WebM / MOV / MKV videos and MP3 / M4A / WAV / OGG / WebM audio are supported" | Compress the file, or convert it to one of the formats listed in the message. |
| Uploading shows "Upload failed: the backend cannot be reached" | The app's backend is not running or is restarting. Make sure the startup window is still open, and upload again a little later. |
| Dragging in a PDF or Word file does nothing | The "Images / Videos" tab only accepts images, videos and audio; other files are ignored without any message. |
| Pasting a screenshot with Ctrl + V does nothing | Paste-to-upload does not trigger while the cursor is in an input box. Click an empty part of the page first. |
| The detail page has no "Approve / Decline" card | Only offers that came from OfferBox / TechOffer sync and whose site status is still waiting for your answer have it; an offer already approved on OfferBox has only "Withdraw". Sync once first. |
| Approving / declining shows "This offer is not waiting for an answer, …" or "… this offer no longer waits for an answer (expired or already answered), so nothing was done. …" | The offer can no longer be answered on the site, and the app submitted nothing. Sync once to check the latest status. |
| Approve / decline shows "failed", with the reason "The … page did not look as expected and its buttons were not found, so nothing was submitted. …" or "… refused it (…)" | Nothing was submitted. Act on the site directly, then sync once. The log is in `backend/data/<site name>_action.log`, and a screenshot of the page at that moment is in `backend/data/<site name>_action_failed.png`. |
| Approve / decline shows "failed", with the reason "Could not confirm that … took it; it may have gone through. Check on the site" | **Do not retry right away.** Check on the site first, then sync once. The log and screenshot are in the same places as above. |

### 17-6. Company research and AI analysis

| Symptom | Cause and what to do |
|---|---|
| "Start research" is gray | The AI is not set up yet. See [6-6 AI model](#6-6-ai-model). |
| The research report's total score shows "—" and there is no grade | No verifiable new-graduate monthly salary was found, so no total score is given. Look at the numbers excluded under "Number check" in the report, or re-run the research some time later. |
| I changed my education, but the score did not change | Existing reports are not recalculated automatically. After confirming your education, click "Re-run research". |
| Two offers have exactly the same research report, and clearing one clears the other too | Reports are saved by company name, so companies with the same name share one report. |
| "No web pages about this company were found, so no result was saved. Check that the company name is correct." appears | Change the company name to its full official name and try again. |
| "DeepSeek Search is unreachable right now. Check your network and try again in a few minutes." or "… web search is not available right now. Check your network or quota and try again in a few minutes." appears | The web search step failed; the existing report is not affected. Try again in a few minutes; if it keeps failing, go to "Settings" → "AI model", click "Test", and look at the reason for the "Web search" item. |
| "The AI could not read anything from the pages found (rate limit or a broken connection), so no result was saved and the previous one is kept. Please try again later." appears | As the message says, click "Re-run research" again a little later. |
| "A background check for this company is already running", "This company is already being researched. Try again later." or "A batch background check is already running" appears | Research for the same company is already running (companies with the same name share one report), or queued research from the list has not finished. Wait for it to complete. |
| A row in the Offer list has no "Research" button | Companies that already have a total score do not show this button. Open the detail page and click "Re-run research". |
| I set a "Most wanted company", but the scores did not change, and below it says "This company has no research total yet. Scores are scaled against it once its research is done." | That company has no research total score yet. Set up the AI first, then click "View" to go to the benchmark research page and run the research. The company name must be written exactly as in the offer for the report to be shared. |
| With "Auto company research" on, older offers were not researched | It only applies to offers added after you turned it on, whose status is still active and whose company has no report yet. For older offers, click "Research" in the list. |
| After turning on "Auto-analyze mail and messages", the AI was suddenly called many times | Once turned on, it analyzes every company that still has unanalyzed messages or mail, once per company. |
| Automatic research or analysis failed, but I saw no message | Failure messages only pop up if the matching page is open at that moment. The reason a research run failed can be seen under "AI log" in that company's "Company research"; AI analysis failures leave no record, so run it once more by hand in that company's "AI analysis" to see the reason. |
| Clicking "Analyze" shows "This company has no messages or mail to analyze yet" | AI analysis reads the site messages from sync and the mail assigned to this company. Sync first, or assign mail to it on the "Mail" page. |
| The "Analyze new" button is gray | There are no new messages or mail. To reread everything, click "Redo all". |
| Acting in "AI analysis" shows "… is no longer in the analysis (it may have just been regenerated). Please reload the page" | The analysis result has just been regenerated (for example, automatic analysis just ran), and the page still shows the old content. Reload the page and try again. |
| A to-do I have clearly finished is still in the list | Click "Got it" to fold it; after you send a reply through the app it is analyzed again automatically, and finished items usually disappear; you can also run the analysis again yourself. |
| A schedule the AI found does not appear in the calendar | Schedules found by the AI are only candidates; in "AI analysis", click "Add to schedule" on each one and confirm. |
| The "Messages" tab is empty | Messages come only from OfferBox / TechOffer sync; offers added by hand have no messages. |
| Video analysis stops at "Downloading the speech recognition model small…", or shows "The speech recognition model could not be downloaded (huggingface.co must be reachable): …" | The first use downloads a model of about 480 MB, which requires access to huggingface.co. Check your network and try again. |
| Video analysis shows "This video has no sound to transcribe", "No speech was recognized in this video" or "Could not read this video: …" | Analysis works by turning speech into text: without an audio track, without anyone speaking, or with a damaged file, it cannot analyze. Use another file, or convert it to MP4 and upload it again. |
| Video analysis failed, but shows "The transcript is saved, so you can analyze again right away" | After fixing the AI problem, click "↻ Analyze again"; there is no need to transcribe again. |
| The second video keeps showing "Queued, waiting for another video to finish transcribing…", and the computer is sluggish | Transcription uses the whole CPU and handles only one file at a time. Wait for the first one to finish, or click "Stop". |

### 17-7. Mail

| Symptom | Cause and what to do |
|---|---|
| Gmail "Test connection" shows "Could not log in to Gmail: check the address and the app password (2-Step Verification must be on; this is not your Google account password)" | Make sure you entered the **app password**, not your Google account password. It does not matter if the pasted password contains spaces. |
| "Cannot reach Gmail: …" appears | The network cannot reach Gmail's servers. Check your network (and any proxy or firewall) and try again, and make sure IMAP is enabled in Gmail's settings. |
| "First fetch" on the Mail page is gray | The top of the page shows "Gmail is not set up yet. Enter the address and an app password in Settings first.": click "Open Settings" and fill in "Gmail". |
| "The first fetch has not been done yet. Click "First fetch" first" appears | "Fetch new mail" only reads mail that arrived since the last fetch, so a "First fetch" must be completed once first. |
| "Mail is already being fetched" appears | A fetch (manual or scheduled) is already running. Wait for it to finish. |
| The first fetch is slow | Normal; with a lot of mail it can take tens of minutes. You can click "Stop", and clicking again continues from where it stopped. |
| Mail from long ago was not read in | Only mail in the inbox (and "Sent") is read; archived mail cannot be read. |
| A mail's text is incomplete, or it has a subject but no text | At most 20,000 characters of text are saved; for mail over 8 MB only the headers are saved, without the text. See the full content in Gmail. |
| Downloading an attachment shows "Gmail no longer has this mail (it may have been deleted)" | Attachments are not stored on your computer; they are read from Gmail each time. Once the original mail is deleted, they cannot be downloaded. |
| Scheduled fetching is on, but mail does not come in automatically | If the Settings page shows "No mail has been fetched yet: fetch once by hand on the Mail page first, then the scheduled fetch starts.", complete a first fetch by hand; also, the Gmail address and app password must be saved, and it only runs while the app is running. |
| The Settings page shows "Fetching mail failed at …: …. Sending mail uses the same login; once fixed, click Test connection to check" | The latest fetch (including scheduled fetches) failed. Deal with the reason after the colon, then click "Test connection". |
| Mail I read in the app also becomes read in Gmail, mail I delete goes to Gmail's trash, and labels named after companies appear in Gmail | This is the default behavior of "Sync with Gmail" and "Company labels", which you can turn off in "Settings" → "Gmail". See [11-3 Does fetching mail change Gmail?](#11-3-does-fetching-mail-change-gmail). |
| The Settings page shows "Syncing to Gmail failed at …: … (it is tried again by itself)" | Read, archive, delete or label changes could not be written back to Gmail. The app retries automatically, so usually there is nothing to do; if it keeps appearing, click "Test connection" to check the sign-in. |
| A mail was assigned to the wrong company automatically | Choose the correct company in the drop-down. Once you have decided by hand, the app will not change that mail automatically again. |
| A mail clearly from a company was not assigned automatically | It is not assigned automatically when the company name is too short (fewer than 2 kanji or kana, or fewer than 3 English letters) or when one mail points to several companies. Assign it by hand once, and later mail from the same sender follows; the exception is the shared addresses of job sites, whose mail is assigned automatically only when the company name appears in the subject, the sender name or the start of the text. |
| Excluding a sender shows "… is a public mail provider and cannot be excluded as a whole. Exclude the specific address instead" | Public mail domains (such as gmail.com) cannot be excluded as a whole domain. Exclude the specific address instead (in the exclude window, choose "Only this address: …"). |
| I clicked send and changed my mind | Within the undo time (5 seconds by default), click "Undo" in the message; a scheduled mail can be put back into the drafts before its time by clicking "Back to drafts" under "Scheduled". Otherwise it cannot be taken back. |
| Clicking "Undo" or "Back to drafts" shows "This mail has started to go out; it is too late to undo" | The undo time has passed and the mail is being sent; it cannot be taken back. |
| A scheduled mail was not sent on time | It is only sent while the app is running. If the app was closed at that time, it is sent the next time the app starts. |
| Scheduling a site message shows "To send a message at a set time, enter the … account and password in Settings first (it runs in the background, nobody can log in by hand)" | Save this site's account and password in "Settings" → "Job sites", or send it right away instead. |
| It shows "The app was closed while this was being sent, so it may or may not have gone out. Check your mailbox or the site before deciding to send it again" | First check Gmail's "Sent" or the site, then decide whether to send it again. |
| A failed send never went out | Failed sends are not retried automatically (while the page is open, "The mail “subject” was not sent: …" pops up at the bottom right). Open it from the "Drafts" tab on the Mail page and send it again, or click "Send again" in the "Drafts & sending" panel. |
| Sending failed with the reason "The attached files of this mail are missing, so it was not sent. Open it and attach them again: …" | The mail was not sent. Open it, add the attachments again, then send. |
| The "Send" button cannot be clicked | There must be at least one recipient, and attachments must total no more than 25 MB (beyond that it shows "The attachments add up to …, more than Gmail’s 25 MB limit. Remove some"). The AI reply window also requires both subject and text to be non-empty, and a scheduled send time must be later than now. |
| Sending shows "“…” is not a valid mail address" or "The mail has no subject, text or attachment, so it cannot be sent" | Correct the wrong address in To, Cc or Bcc; there must be at least one of subject, text or attachment. |
| The signature in an AI draft is "〇〇", or it shows "The draft still has “〇〇”; fill it in before sending" | "〇〇" in the signature: fill in your full name, school and faculty / department under "Entry sheets" → "Basic information", or fill in a signature in the settings, then regenerate. "〇〇" elsewhere in the text is something you need to decide yourself (for example which date to pick); replace it with the actual content directly. |
| The draft was gone after I closed the AI reply window | A step-2 draft is saved automatically, and again when the window closes: click "Continue editing" in the company's "Drafts & sending" panel. Points written in step 1, before a draft was generated, are not saved. |
| The "Messages" tab has no "New message" button | Only offers that came from OfferBox / TechOffer sync can send site messages. |
| A site message failed to send, with the reason "The message box or send button was not found on the … chat page, so nothing was sent. A screenshot of the page is saved in the data folder" or "… rejected the message (…)" | The message was not sent. A screenshot of the page at that moment is in `backend/data/<site name>_reply_failed.png`, and the log is in `backend/data/<site name>_reply.log`. Reply on the site directly. |
| A site message failed to send, with the reason "Could not confirm that … took the message; it may have gone out. Check the site before deciding to send it again" | **Do not resend right away.** First check on the site's chat page whether the message is there. |
| After "Learn now", it shows "The last learning run failed: Nothing to learn from yet: fetch mail once (Gmail’s Sent folder is read too), or send a few AI replies" | Fetch mail once first, or send a few mails with AI reply, then click "Learn now". |

### 17-8. Calendar and reminders

| Symptom | Cause and what to do |
|---|---|
| No desktop notifications | On the "Calendar" page, click the **🔔 Enable desktop notifications** button in the toolbar to turn them on; see [12-4 Reminders and desktop notifications](#12-4-reminders-and-desktop-notifications). If you refused notifications in the browser before, clicking the button does not ask again; in the browser's site settings, set "Notifications" for this app's address to "Allow", then reload the page. Reminders at the bottom right of the page need no setup. |
| A schedule's time came but there was no reminder | Reminders are only sent while the app page is open in the browser, and checked about once a minute; for a schedule without an end time, if you open the page more than 15 minutes after it started, the reminder is not sent late. Also check whether the schedule is set to "No reminder", whether it is marked done, and whether the company is already "Declined / Rejected / Closed". |
| The same reminder popped up again | The record of what has already been reminded is kept in the current browser. After switching browsers, clearing browser data, or changing the schedule's time or reminder setting, you are reminded once more. |
| Reminders for all-day or deadline schedules pop up in the middle of the night | They are calculated from 0:00 on that day, so "1 h before" means 23:00 the day before. To be reminded during the day, change it to a schedule with a specific time. |
| "Reply deadlines" and "ES deadlines" give no reminders | They are only marks on the calendar, not schedules. To be reminded, add a separate schedule of the "Deadline" type. |
| A company's schedules disappeared from the calendar | Once the offer's status becomes "Declined / Rejected / Closed", its schedules are no longer shown in the calendar or reminders, but they are still on the "Schedule" tab of that offer's details. |
| Clicking "Connect Google Calendar" shows "Enter the Google OAuth client ID first" | First fill in the client ID and client secret in "Settings" → "Calendar sync"; for how to get them, see [6-5 Calendar sync](#6-5-calendar-sync). |
| Connecting iCloud shows "Calendar sign-in failed: check the account and app-specific password, or connect again" | Make sure you entered your Apple ID and an **app-specific password** (in `xxxx-xxxx-xxxx-xxxx` format), not your Apple ID password. |
| The sync result shows "Not synced: pick the calendar to sync with first" | It is connected but no calendar is chosen yet. Choose a calendar under "Sync with", or choose "New calendar" to create one. |
| I changed or added events in my phone's calendar, but nothing changed in the app | "Scheduled sync" is off by default. Go to "Settings" → "Calendar sync" and click "Sync now", or set "Scheduled sync" to an interval. |
| Events I created in my phone's calendar were not imported into the app | The title must contain the company name of one of your offers; repeating events are not imported; the event must be in the calendar chosen under "Sync with"; and its start must be between 30 days ago and 365 days ahead. |
| Schedules in the app disappeared by themselves | When the matching event is deleted in the external calendar, the schedule in the app is also deleted on sync, and it cannot be recovered. |
| A schedule without an end time became 1 hour long in Google / iCloud | Events in external calendars must have an end time, so the app writes it as 1 hour. In the app it still has no end time. |
| Changes in the app do not appear in the external calendar | "Live sync" is off by default. Set it to "On", or click "Sync now" by hand. |
| "Sync failed: the calendar refused the sign-in, please connect again" appears | The authorization has expired. Click "Disconnect" and connect again. |
| "Sync failed: …" or "Calendar request failed: …" appears | Usually a network problem or the calendar service being temporarily unavailable. Check your network and click "Sync now" to try again; if it keeps failing, "Disconnect" and connect again. |
| The page will not open after Google Calendar authorization | Open the app at a `localhost` or `127.0.0.1` address, then connect again. |

### 17-9. Entry sheets and questions to ask

| Symptom | Cause and what to do |
|---|---|
| A red "Save failed" appears next to an ES field, or "Auto-save failed: …" appears | Make sure the app is still running; typing in that field again retries. If "Leave this page?" appears when you leave, click "Cancel" to stay first and copy the text out. |
| I changed the base version, but a company's ES did not change with it | Normal. A company version copies the base version only once, when it is created. On that company's "ES" tab, click "Compare with base" and then "Replace with base"; or click "Delete this version" and then "Create from the base" again. |
| A company's "ES" tab does not show basic information, education or qualifications | These are the same for every company and are edited only on the "Entry sheets" page. |
| A company's "ES" tab shows "The ES has no "Other content" fields yet. Add them on the ES page first." | A company version rewrites the modules in the "Other content" section. First go to the "Entry sheets" page and click "+ Add module". |
| I deleted a module on the ES page, and that field disappeared for every company | When a shared module is deleted, its content in every company version is deleted too, and it cannot be recovered. Confirm before deleting. |
| I cannot find the "✨ AI write" button | It exists only on the text fields of modules in the "ES" tab of offer details. The "Entry sheets" page and fields outside "Other content" do not have it. |
| AI writing shows "The AI returned nothing. Please try again" | Click "Generate" again; if it keeps happening, go to "Settings" → "AI model" and click "Test" to check the AI. |
| The ES text written by the AI is in Japanese, or too long or too short | It always writes in Japanese, at a length close to this field in the base version (about 400 characters when that field is empty in the base version). To set a length, say so in "Tell the AI what to change (optional)". |
| The "ES deadline" disappeared from the calendar | It is shown only for versions whose status is "Draft" and that have a deadline. |
| I cannot find the "✦ Generate from research" button | Choose a company in the scope drop-down first, or come in by clicking "Prepare questions" on an offer's detail page. |
| Generating questions shows "This company has not been researched yet. Run it first on the "Company research" tab of the offer." | Run the research once on the "Company research" tab of that company's detail page first. |
| After "Generate again", the previous batch of candidates is gone | New candidates replace the old ones. To keep some, click "Add selected" first. |
| Suggested questions I deleted came back after clicking "Load suggestions" | Loading checks whether a question already exists by its text, and adds back any that are missing. |
| I want to change the order of questions | Manual ordering is not supported. Use "★ Key" with the filter to highlight important questions. |
| After deleting an offer, its company questions are gone | Normal; they are deleted with it. To keep them, first change the questions' "For" to "General (any company)". |
