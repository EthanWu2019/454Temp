# Application Layer

This directory contains the application's **use cases**. It coordinates the flow of data to and from the domain entities by executing business rules in the right order, without depending on UI, hardware libraries, or file formats.

## Key Use Cases
- **Roster Management**: Import runner data from a CSV roster and load/save it for reuse.
- **Workout Setup & Control**: Load workout configuration (intervals/rest rules), start a group workout, and manage the overall session state.
- **Timing & Tracking**: Handle timing events such as NFC start scans and RFID lap/finish detections, including duplicate/missed reads and split calculations.
- **Rest Countdown Updates**: Maintain each runner’s rest countdown and produce a sorted view for display (who is resting and how much time remains).
- **Persistence & Offline Support**: Save session progress locally so the system continues working without network access and can recover after restart.
- **Reporting**: Generate a PDF report summarizing results (laps, splits, times, and outcomes), with optional export/email if enabled.
