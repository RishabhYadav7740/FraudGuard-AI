# Architecture

```mermaid
flowchart LR
  PaySim --> Training
  Training --> Joblib
  React --> FastAPI
  FastAPI --> Joblib
  FastAPI --> SQLAlchemy
  SQLAlchemy --> SQLite
  SQLAlchemy --> PostgreSQL
```

```mermaid
flowchart LR
  CSV --> Sample --> TemporalSplit
  TemporalSplit --> TrainFolds --> CandidateModels
  CandidateModels --> Validation --> Threshold --> Holdout
  Threshold --> JoblibPipeline
```

```mermaid
flowchart TB
  Input --> Pydantic --> Preprocess --> Score
  Score --> SHAP --> Store
  Score --> Threshold
  Threshold --> Alert
  Store --> Database
  Alert --> Database
```

```mermaid
erDiagram
  TRANSACTIONS ||--|| PREDICTIONS : scores
  PREDICTIONS ||--o| ALERTS : triggers
  TRANSACTIONS {
    int id PK
    decimal amount
    string type
    json inputs
    datetime timestamp
  }
  PREDICTIONS {
    int id PK
    int transaction_id FK
    float score
    string risk
    json explanation
  }
  ALERTS {
    int id PK
    int prediction_id FK
    string status
    datetime updated
  }
```

```mermaid
sequenceDiagram
  actor Analyst
  participant React
  participant FastAPI
  participant DB
  Analyst->>React: Submit transaction
  React->>FastAPI: POST /predict
  FastAPI->>DB: Commit prediction and optional alert
  FastAPI-->>React: Score and explanation
  React->>FastAPI: GET /analytics
  FastAPI-->>React: Stored operational statistics
```

```mermaid
flowchart LR
  Browser --> Vite_or_StaticFrontend
  Browser --> Uvicorn
  Uvicorn --> ModelArtifacts
  Uvicorn --> SQLite_or_PostgreSQL
  subgraph ContainerDeployment
    Nginx --> StaticFrontend
    APIContainer --> PostgreSQLVolume
  end
```

