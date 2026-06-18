# CEMEX Procurement System - Architecture Overview

## System Architecture

```mermaid
graph TB
    subgraph "Frontend Layer"
        UI[HTML/CSS/JavaScript UI]
        Dashboard[Dashboard]
        EntityMgmt[Entity Management]
        Transactions[Transaction Interface]
    end
    
    subgraph "Backend Layer - Flask API"
        API[Flask REST API]
        Routes[Route Handlers]
        Models[SQLAlchemy Models]
        Utils[Utilities]
        QR[QR Code Generator]
    end
    
    subgraph "Data Layer"
        MySQL[(MySQL Database)]
    end
    
    subgraph "Deployment"
        CodeEngine[IBM Code Engine]
        Container[Docker Container]
    end
    
    UI --> API
    Dashboard --> API
    EntityMgmt --> API
    Transactions --> API
    
    API --> Routes
    Routes --> Models
    Routes --> Utils
    Utils --> QR
    Models --> MySQL
    
    Container --> API
    CodeEngine --> Container
    
    style UI fill:#e1f5ff
    style API fill:#fff4e1
    style MySQL fill:#f0f0f0
    style CodeEngine fill:#e8f5e9
```

## Data Flow - Create Purchase Order

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant API
    participant MySQL
    
    User->>Frontend: Fill PO Form
    Frontend->>API: POST /api/transactions/purchase-orders/materials
    API->>API: Validate Input
    API->>MySQL: Check Requestor Exists
    MySQL-->>API: User Data
    API->>MySQL: Check Materials Exist
    MySQL-->>API: Materials Data
    API->>MySQL: Create Purchase Order
    API->>MySQL: Create PO-Material Links
    MySQL-->>API: Success
    API-->>Frontend: PO Created Response
    Frontend-->>User: Show Success Message
```

## Entity Relationship Overview

```mermaid
graph LR
    User[User] --> |requests| PO[Purchase Order]
    User --> |requests| MO[Maintenance Order]
    User --> |receives| V[Voucher]
    User --> |works at| L[Location]
    
    Vendor[Vendor] --> |supplies| M[Materials]
    Vendor --> |provides| S[Services]
    Vendor -.associated with.- L
    
    L --> |stores| I[Inventory]
    L --> |has| A[Agreement]
    
    M --> |tracked in| I
    M --> |ordered in| PO
    M --> |used in| MO
    M -.covered by.- A
    
    S --> |ordered in| PO
    S -.covered by.- A
    
    I --> |generates| V
    
    style User fill:#ffcccc
    style Vendor fill:#ccffcc
    style L fill:#ccccff
    style M fill:#ffffcc
    style S fill:#ffccff
    style I fill:#ccffff
```

## API Endpoint Structure

```mermaid
graph TD
    Root[/api] --> CRUD[CRUD Endpoints]
    Root --> Trans[Transaction Endpoints]
    Root --> Reports[Report Endpoints]
    
    CRUD --> Users[/users]
    CRUD --> Vendors[/vendors]
    CRUD --> Materials[/materials]
    CRUD --> Services[/services]
    CRUD --> Inventory[/inventory]
    CRUD --> Locations[/locations]
    CRUD --> MO[/maintenance-orders]
    CRUD --> PO[/purchase-orders]
    CRUD --> Vouchers[/vouchers]
    CRUD --> Agreements[/agreements]
    
    Trans --> POTrans[/transactions/purchase-orders]
    Trans --> MOTrans[/transactions/maintenance-orders]
    Trans --> VTrans[/transactions/vouchers]
    Trans --> InvTrans[/transactions/inventory]
    
    Reports --> InvReport[/reports/inventory-status]
    Reports --> POReport[/reports/pending-orders]
    Reports --> VendorReport[/reports/vendor-performance]
    
    style Root fill:#4CAF50
    style CRUD fill:#2196F3
    style Trans fill:#FF9800
    style Reports fill:#9C27B0
```

## Deployment Flow

```mermaid
graph LR
    Code[Source Code] --> Build[Docker Build]
    Build --> Image[Container Image]
    Image --> Registry[Container Registry]
    Registry --> Deploy[IBM Code Engine]
    Deploy --> Running[Running Application]
    
    Config[Environment Variables] --> Deploy
    MySQLConfig[MySQL Credentials] --> Config
    
    Running --> Health[Health Check]
    Health --> |OK| Live[Live Application]
    Health --> |Fail| Restart[Auto Restart]
    Restart --> Running
    
    style Code fill:#e3f2fd
    style Image fill:#fff3e0
    style Deploy fill:#e8f5e9
    style Live fill:#c8e6c9
```

## Frontend Component Structure

```mermaid
graph TD
    App[Main Application] --> Nav[Navigation Menu]
    App --> Router[Page Router]
    
    Router --> Dash[Dashboard Page]
    Router --> Entity[Entity Management Pages]
    Router --> Trans[Transaction Pages]
    
    Entity --> UserMgmt[Users]
    Entity --> VendorMgmt[Vendors]
    Entity --> MaterialMgmt[Materials]
    Entity --> ServiceMgmt[Services]
    Entity --> InvMgmt[Inventory]
    Entity --> LocMgmt[Locations]
    Entity --> MOMgmt[Maintenance Orders]
    Entity --> POMgmt[Purchase Orders]
    Entity --> VoucherMgmt[Vouchers]
    Entity --> AgreementMgmt[Agreements]
    
    Trans --> CreatePO[Create Purchase Order]
    Trans --> CreateMO[Create Maintenance Order]
    Trans --> CreateVoucher[Create Voucher]
    Trans --> QueryInv[Query Inventory]
    
    App --> API_Client[API Client Module]
    App --> Components[Reusable Components]
    
    Components --> Table[Data Table]
    Components --> Form[Form Builder]
    Components --> Modal[Modal Dialog]
    Components --> Toast[Notifications]
    
    style App fill:#1976d2
    style Router fill:#42a5f5
    style Entity fill:#66bb6a
    style Trans fill:#ffa726
    style Components fill:#ab47bc
```

## Security & Data Flow

```mermaid
graph TB
    Client[Client Browser] --> |HTTPS| LB[Load Balancer]
    LB --> |HTTP| App[Flask Application]
    
    App --> |Validate| Input[Input Validation]
    Input --> |Sanitize| Clean[Clean Data]
    Clean --> |ORM| SQLAlchemy[SQLAlchemy ORM]
    SQLAlchemy --> |Parameterized| MySQL[(MySQL Database)]
    
    App --> |CORS| CORS[CORS Headers]
    App --> |Error| Handler[Error Handler]
    Handler --> |Safe| Response[Safe Error Response]
    
    Env[Environment Variables] -.-> |Credentials| App
    
    style Client fill:#e3f2fd
    style App fill:#fff3e0
    style MySQL fill:#f3e5f5
    style Env fill:#ffebee
```

## Key Features Summary

### Core Functionality
- ✅ Complete CRUD operations for 10 entities
- ✅ 6+ specialized transaction endpoints
- ✅ QR code generation for vouchers
- ✅ Multi-entity relationships
- ✅ Inventory tracking with reorder points
- ✅ Purchase order management
- ✅ Maintenance order tracking

### Technical Features
- ✅ RESTful API design
- ✅ MySQL database integration
- ✅ SQLAlchemy ORM
- ✅ Input validation
- ✅ Error handling
- ✅ CORS support
- ✅ Containerized deployment

### User Interface
- ✅ Simple, intuitive design
- ✅ Data tables with sorting/filtering
- ✅ Modal forms for CRUD operations
- ✅ Toast notifications
- ✅ Responsive layout
- ✅ Dashboard with summary cards

### Deployment
- ✅ Docker containerization
- ✅ IBM Code Engine ready
- ✅ Environment-based configuration
- ✅ Auto-scaling support
- ✅ Health checks