# Схема базы данных Digital_flirt

```mermaid
erDiagram
    USERS ||--o{ FAVORITES : "has"
    USERS ||--o{ BLACKLIST : "has"
    CANDIDATES ||--o{ FAVORITES : "is in"
    CANDIDATES ||--o{ BLACKLIST : "is in"

    USERS {
        int id PK
        int vk_id UK
        string first_name
        string last_name
        string city
        int age
        int gender
        timestamp last_activity
    }

    CANDIDATES {
        int id PK
        int vk_id UK
        string first_name
        string last_name
        string city
        int age
        int gender
        string profile_link
        text top_photos
    }

    FAVORITES {
        int id PK
        int user_id FK
        int candidate_id FK
        timestamp created_at
    }

    BLACKLIST {
        int id PK
        int user_id FK
        int candidate_id FK
        timestamp created_at
    }