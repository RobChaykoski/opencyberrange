# Editing Lab Metadata

You edit an exercise's metadata to fix its name, set the run duration, set difficulty, or move it into a different track and level. The Details tab of the Edit Exercise modal holds these fields.

## Prerequisites

- An admin account. See [Admin Panel Overview](01_Admin_Panel_Overview.md).
- The Exercise library tab. See [Managing Labs](08_Managing_Labs.md).

## Open the Details tab

1. On the Exercise library tab, find the exercise and click the **Edit exercise** action (the pencil icon) on the row.
2. The modal opens with two tabs at the top, **Details** and **Compose**. Stay on **Details**.

<figure markdown>

![Edit Exercise modal open on the Details tab with name, duration, difficulty, track, and level fields](img/admin-edit-lab.png)

<figcaption>The Edit Exercise modal's Details tab edits the exercise name, duration, difficulty, track, and level.</figcaption>
</figure>

## Fields on the Details tab

| Field | What it sets |
| --- | --- |
| Name | The exercise name shown in catalogs and tables |
| Duration (minutes) | The expected run time |
| Difficulty | Beginner, Intermediate, or Advanced |
| Track | The track the exercise belongs to, or Course Assessments for no track |
| Level | The level within the chosen track; appears once a track is selected |

The Compose tab holds the Docker Compose definition and is a separate concern from metadata.

## Tool requirements

A lab row can name up to three tools the exercise expects (for example `nmap`,
`wireshark`, `ghidra`). Learners see these chips before launching, so they can
match an exercise to the tools they have.

The list is not edited in this form. It comes from the lab's own `lab.yaml`
`tools:` block, or from the central requirement file
`platform/backend/app/data/lab-tools.yaml` when the lab does not declare its own.
A deploy runs `python -m app.scripts.sync_lab_tools`, which refreshes only the
`labs.tools` column from those sources; it does not rescan or change any other
metadata. The audit in `docs/LAB-TOOL-AUDIT.md` lists the labs still without a
declared tool set.

!!! note "Tool metadata does not change the lab hash"
    The central file lives outside the signed `lab_hash`, so adding or correcting
    a tool requirement does not invalidate competency reviews or the lab's
    attested contract.

## Save the change

1. Edit the fields you need.
2. Click **Save Changes**.

**What you should see:** the modal closes and the row reflects the new values, for example the changed difficulty badge or track placement.

```mermaid
flowchart LR
  R[Exercise row] --> P[Click pencil]
  P --> D[Details tab]
  D --> N[Name, Duration, Difficulty]
  D --> T[Track and Level]
  N --> S[Save Changes]
  T --> S
```

!!! warning "A re-scan can overwrite manual edits"
    Some metadata is read from the lab definition on disk during a scan. Editing a field here, then running **Scan for Exercises**, can overwrite your change with the value from the definition. Edit the lab definition itself when you want the change to survive a scan.

!!! note "Difficulty is a single word"
    The difficulty value is stored in a short column. Use a single-word value (Beginner, Intermediate, Advanced); a compound value can fail to save.

To assign an exercise to a track that does not yet exist, build the track first under Exercises, Tracks and Levels. To change the active state or visibility instead of metadata, see [Enabling and Disabling Labs](09_Enabling_and_Disabling_Labs.md).
