# GitHub OAuth 2.0 Authorization Code Flow

```mermaid
sequenceDiagram
    participant U as User
    participant F as FastAPI
    participant G as GitHub

    U->>F: GET /login
    F-->>U: Redirect to GitHub
    U->>G: Login and authorize
    G-->>U: Authorization code and state
    U->>F: GET /callback
    Note over F: Verify state
    F->>G: Exchange code with PKCE
    G-->>F: Access token
    F->>G: GET /user
    G-->>F: GitHub user profile
    F-->>U: Authentication successful
```

## Security

- Credentials are stored in .env.
- State verification helps prevent CSRF.
- PKCE protects the code exchange.
- Access tokens are masked in execution reports.
