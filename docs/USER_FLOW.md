# RentIt Main Workflow

```mermaid
flowchart TD
    A[Owner registers] --> B[Owner creates product with image]
    B --> C[Renter browses products]
    C --> D[Renter searches/filters with GET form]
    D --> E[Renter selects valid start and end dates]
    E --> F{Dates valid and no confirmed overlap?}
    F -- No --> G[Show server-rendered validation error]
    F -- Yes --> H[Create pending booking and calculate total]
    H --> I[Owner reviews booking]
    I --> J{Owner decision}
    J -- Reject --> K[Booking becomes rejected]
    J -- Approve --> L[Booking becomes approved]
    L --> M[Owner marks handed over]
    M --> N[Owner marks returned]
    O[Admin logs in] --> P[Reviews users and products]
    P --> Q[Approve, deactivate, or remove listing]
```

Invalid paths include self-rental, past dates, end date not after start date, overlapping confirmed bookings, unauthorized ownership access, invalid uploads, invalid CSRF, and invalid status transitions.
