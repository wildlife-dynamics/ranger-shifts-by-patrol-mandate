# Ranger Shifts by Patrol Mandate

Counts how many **shifts** each ranger worked, by patrol mandate (the *Patrol purpose* recorded
in EarthRanger), for example **Night** and **Joint** patrols. It exists so that shift-based
bonuses can be calculated from EarthRanger data instead of by hand.

You get a table with one row per ranger and a CSV file with the same table.


---

## User's guide

### 1. Before you run it

- You need an EarthRanger connection (the *Data Source* in the form) with access to patrols.
- The workflow reads the **Patrol purpose** and **participants** of each patrol leg, as entered in
  the patrol details in EarthRanger. A patrol that has no purpose, or no participants, is not
  counted. Make sure rangers are added to the patrol and the purpose is set.
- It does **not** read the older "Patrol Information" event. Patrols that were recorded only
  there are not counted (see [Known limits](#known-limits)).

### 2. Run it

1. Open the workflow, **Ranger Shifts by Patrol Mandate**, in Ecoscope (desktop app or web).
2. Fill in the form (table below). For a normal run you only need the **Data Source** and the
   **Time Range**.
3. Run it. The result opens as a dashboard with the table. The **Files** tab has the CSV.

| Section | Field | What to set |
|---|---|---|
| Workflow Details | Name, Description | Free text shown on the dashboard. |
| Data Source | EarthRanger connection | The EarthRanger site to read patrols from. |
| Time Range | Since, Until, Time zone | The period to count. Start at 00:00 on the first day and end at the end of the last day. The time zone is the site's local time, for example Africa/Nairobi. |
| Patrol Types | Patrol types | Optional filter. Leave empty to count all patrol types. |
| Patrol Configuration | Patrol Configuration Field | Where the mandate is read from. Only *Patrol purpose* is available. |
| Shift Counting | Values to Include | The purposes to count, one column each. Default: **Night** and **Joint**. |
| Shift Counting | Timezone | The time zone used to decide the day and the night window. Default: Africa/Nairobi. |

**Advanced Configurations** (leave the defaults unless you need to change the rule):

| Field | Default | Meaning |
|---|---|---|
| Name Column Title | Ranger | Heading of the name column. |
| People ID Column | not set | Match people by an ID column instead of by name. The workflow does not pass one at present. |
| Limit To Time Window | on | Count a *window* purpose (Night) only when the patrol starts inside the window below. Turn it off to count every Night patrol whatever time it starts. |
| Categories With A Time Window | Night | The purposes the window applies to. |
| Window Start / Window End | 20:00 / 05:00 | The night window, local time. It may cross midnight. |

### 3. Read the results

The table has one row per ranger:

| Column | Meaning |
|---|---|
| **Ranger** | The ranger's display name from EarthRanger. |
| **Night Shifts** | Number of distinct night shifts. |
| **Joint Shifts** | Number of distinct joint shifts. |
| *(one column per extra purpose you chose)* | Same idea, for example *Routine Shifts*. |
| **Total Shifts** | Number of distinct shifts across all the chosen purposes. **Not** the sum of the columns. |

Rows are sorted by **Total Shifts** (highest first), then by name. A ranger with no counted
shift for the chosen purposes does not appear. The CSV in the **Files** tab is the same table,
starting with the name column, and opens directly in Excel.

### 4. What counts as one shift

A ranger is counted **once per shift**, however many patrols or legs they were on in it.

- **Night shift.** A patrol that **starts** between 20:00 and 05:00 (local time) belongs to a
  night shift. A start after midnight belongs to the **evening before**, so a night that crosses
  midnight is one shift. The end time does not matter: only the start time decides.
- **Day shift.** Any other patrol belongs to a day shift, counted **once per calendar day**.
- **Day and night are separate shifts**, even on the same date.
- **Night patrols that start outside 20:00 to 05:00** (for example 19:30) are **not** counted as
  Night, unless you turn *Limit To Time Window* off.
- Patrols with no start time, or with a purpose you did not select, are ignored.

Examples (local time):

| Patrols for one ranger | Night | Joint | Total |
|---|---|---|---|
| Night at 21:00 and Night at 23:30, same night | 1 | 0 | 1 |
| Night at 21:00 on 1 Dec and Night at 02:00 on 2 Dec | 1 | 0 | 1 |
| Night at 00:30 on 2 Dec and Night at 21:00 on 2 Dec | 2 | 0 | 2 |
| Night at 19:30 (outside the window) | 0 | 0 | 0 |
| Joint at 10:00 and Joint at 14:00, same day | 0 | 1 | 1 |
| Joint at 10:00 and Night at 21:00, same date | 1 | 1 | 2 |
| Joint at 22:00 and Night at 21:00, same date | 1 | 1 | 1 |

The last two rows differ because a Joint patrol at 22:00 happens during the night shift, while a
Joint patrol at 10:00 is a separate day shift.

### 5. If something looks wrong

| You see | Likely reason |
|---|---|
| "No patrols in range" | No patrols overlap the time range, or none match the patrol type filter. Check the dates and the time zone. |
| A ranger is missing | None of their patrols has a purpose and that ranger as a participant, or the purpose is not among *Values to Include*. |
| Night is lower than the number of night patrols | Several patrols were in one night (counted once), or some started outside 20:00 to 05:00. |
| Joint is 0 for everyone | No patrol in the range has *Joint* as its purpose in the patrol details. |
| Counts are lower than a manual count for earlier dates | Those patrols may only exist in the old Patrol Information event. See below. |

### Known limits

- **One source only.** The workflow reads the Patrol purpose in the patrol details. Patrols
  recorded only in the old *Patrol Information* event are not counted. Where both were used on the
  same dates, only the patrol details are read here, so nothing is counted twice. Add the older
  figures separately, and avoid adding the two for the same night.
- **Names, not IDs.** Rangers are matched by display name, ignoring case and spaces. Two
  people with exactly the same name would be merged, and a person renamed during the period would
  appear twice.
