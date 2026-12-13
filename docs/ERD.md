# RentIt ERD

```mermaid
erDiagram
    USER ||--o| OWNER_PROFILE : has
    USER ||--o| RENTER_PROFILE : has
    USER ||--o{ PRODUCT : owns
    USER ||--o{ BOOKING : creates
    PRODUCT ||--o{ BOOKING : receives
    PRODUCT ||--o{ REPORT : has

    USER {
      int id PK
      string email UK
      string password_hash
      string role
      string full_name
      boolean is_active
      datetime created_at
    }
    OWNER_PROFILE {
      int id PK
      int user_id FK
      string phone
      string location
      text bio
    }
    RENTER_PROFILE {
      int id PK
      int user_id FK
      string phone
      string location
    }
    PRODUCT {
      int id PK
      int owner_id FK
      string name
      string category
      text description
      decimal daily_price
      string rate_unit
      datetime created_at
      string pickup_location
      string condition
      string image_path
      boolean is_available
      boolean is_active
    }
    BOOKING {
      int id PK
      int product_id FK
      int renter_id FK
      date start_date
      date end_date
      int rental_days
      decimal total_price
      string status
      datetime created_at
    }
    REPORT {
      int id PK
      int product_id FK
      string reason
      string status
      datetime created_at
    }
```
