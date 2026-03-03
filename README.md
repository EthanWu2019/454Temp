# CSE 4504 Team Project

## GitHub Workflow
During the development of this project, the following workflow will be used for each stage (feature). The diagram shows the workflow for feature_1. For each subsequent feature, the same workflow will be used (replacing feature_1 with a different feature number or name).

```mermaid
flowchart TD
    Start([Start Project]) --> InitFeature[Create 'feature_1' branch from main]
    subgraph Team_Start [Team Design Work]
    InitFeature --> Design[Design interfaces, commit and push to 'feature_1']
    Design --> DivideTasks[Divide implementation work among teammates. Update README.md file with Work Assignment section, specifying individual implementation responsibilities.]
    end

    subgraph Indiv_Work [Individual Development Work]
    DivideTasks --> BranchInd[Create individual task branch]
    BranchInd --> Implement[Implement assigned components]
    Implement --> PR_Ind[Open PR from individual task branch to 'feature_1']
    end
    style Indiv_Work fill:#96C9F2

    subgraph Team Integration Work
    Review_Ind -- Changes Needed --> Implement
    PR_Ind --> Review_Ind{Team Review}
    Review_Ind -- Approved --> Merge_Ind[Merge to 'feature_1']    
    Merge_Ind --> Pull[Pull updated 'feature_1']
    Pull --> Test[Run integration tests]
    Test --> Fix{Bugs Found?}
    Fix -- Yes --> FixCommit[Commit fixes to 'feature_1']
    FixCommit --> Test
    Fix -- No --> FinalPR[Open PR from feature_1 to 'main']
    FinalPR --> Review_Final{Final Review}
    Review_Final -- Approved --> MainMerge[Merge to 'main']
    end

    MainMerge --> Done([Feature Complete])
```

---

## Developer's Guide

### Project Overview
This is an **Interval Training Software** designed for coaches to track runner performance using NFC and RFID hardware. It follows a **Clean Architecture** approach, separating code into Domain, Application, and Infrastructure layers.

### Prerequisites
* **Language**: Python 3.10+
* **Tools**: Standard command-line terminal.
* **Dependencies**: None for this design phase. All logic uses code stubs and dummy implementations.

### How to Run
This application runs as a Command Line Interface (CLI). To execute the interface demonstration:
1. Ensure you are in the project root directory.
2. Run the main entry point:
   `python main/main.py`
3. The program will output simulated results for:
   * Loading/reusing a runner roster from CSV.
   * Configuring workout parameters (distance, rest, laps).
   * Simulating group start and sensor detection (NFC/RFID).
   * Generating a completion report saved as `output.txt`.

---

## Work Assignment

Individual implementation responsibilities for the next phase:

| Team Member | Module / Task | Description |
| :--- | :--- | :--- |
| **Chengze Wu** | **Main & Integration** | Managing the main CLI flow, coordinating layer communication, and handling final integration. |
| **Panwang Ying** | **Infrastructure (CSV/Persistence)** | Building the CSV parser to load rosters and logic to save workout data locally. |
| **Otto Ma** | **Application Use Cases** | Implementing workout control logic, timing calculations, and rest period transitions. |
| **Boyu Yang** | **Domain Entities** | Implementing core business rules, validation (positive distance, unique tags), and Runner objects. |


---

## Running Tests

1. Install test dependencies:
```bash
pip install -r requirements.txt
```
2. Run all tests
```bash
pytest -q
```

## Feature 1 Testing Plan (Ownership)

- **Otto Ma**: Write tests for `application/use_cases.py` (Feature 1 workflow: load roster, group start, RFID/NFC events, resting/running queries & sorting).
- **[Boyu Yang]**: Write tests for `domain/` (entities + validators: core business rules and state transitions).
- **[Panwang Ying]**: Write tests for `infrastructure/` (CSV parsing in `file_parser.py` and persistence/output in `persistence.py`).
- **[Chengze Wu]**: Write tests for `controller/` (CLI/controller glue + one end-to-end integration test that simulates a Feature 1 flow without manual input).