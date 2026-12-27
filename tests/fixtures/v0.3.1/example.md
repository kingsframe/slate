<!-- slate-plan:f2d48952c8260c51 -->

Report example/fund-admin#42 · Review owner: alex

## Original report
```
Administrators chase late tasks every month. Just send daily emails.
```

## Proposed investigation and change

Reported problem (unverified)
```
Administrators report repeated manual follow-ups on overdue tasks.
```

Check before implementation
```
Compare delivery logs and overdue rates by firm before changing frequency.
```

Proposed change
```
If delivery works, pilot a weekly digest in a small group of firms.
```

AC1
```
An eligible user gets one digest per week and no completed tasks appear.
```

## Desired outcome
```
Manual follow-ups per 1,000 tasks: 120 → 80
Source: Synthetic operations report, prior 30 days
Review after 720 hours
```

## Next action
Verify the premise and leave supporting evidence. To approve this exact plan, the owner must post a separate comment containing only

```
/slate approve f2d48952c8260c51
```

<details><summary>Portable plan</summary>

```json
{
  "draft": {
    "acceptance": "An eligible user gets one digest per week and no completed tasks appear.",
    "check": "Compare delivery logs and overdue rates by firm before changing frequency.",
    "problem": "Administrators report repeated manual follow-ups on overdue tasks.",
    "proposal": "If delivery works, pilot a weekly digest in a small group of firms."
  },
  "id": "f2d48952c8260c51",
  "project": {
    "baseline": 120,
    "baseline_source": "Synthetic operations report, prior 30 days",
    "issue": "example/fund-admin#42",
    "metric": "Manual follow-ups per 1,000 tasks",
    "owner": "alex",
    "report": "Administrators chase late tasks every month. Just send daily emails.",
    "target": 80,
    "window_hours": 720
  }
}
```

</details>