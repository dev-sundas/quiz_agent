# Project Plan: Quiz Agent

## Phase 1: Project Setup
- Initialize FastAPI project with a modular directory structure (`/api/v1`, `/models`, `/schemas`, `/core`).
- Install core dependencies: `fastapi`, `uvicorn`, `sqlalchemy`, `psycopg2-binary`, `pydantic[email]`.
- Configure Neon database connection and manage credentials securely using environment variables.
- Implement environment variable loading with Pydantic's `BaseSettings` for robust configuration.

## Phase 2: Authentication System
- Design the `users` table schema with fields for `username`, `hashed_password`, and `role`.
- Implement password hashing and verification using `passlib` with `bcrypt`.
- Create a `/api/v1/auth/register` endpoint for new user creation with validation.
- Design a JWT strategy including access and refresh tokens.
- Store refresh tokens in a database table or Redis for enhanced security.
- Create a `/api/v1/auth/login` endpoint to authenticate users and issue JWTs.
- Create a `/api/v1/auth/refresh` endpoint to issue new access tokens using refresh tokens.
- Implement token invalidation on logout or password change.
- Implement dependency-based authentication middleware (`Depends`) to verify JWTs and protect endpoints.
- Add role-based access control to restrict access to creator-only features.

## Phase 3: Quiz Core (CRUD)
- Define the `quizzes` table schema, linking to the `users` table via a `creator_id`.
- Create Pydantic schemas for quiz creation, updates, and API responses.
- Implement RESTful APIs for quizzes: `POST /api/v1/quizzes`, `GET /api/v1/quizzes`, `GET /api/v1/quizzes/{id}`, `PUT /api/v1/quizzes/{id}`, `DELETE /api/v1/quizzes/{id}`.
- Implement pagination (e.g., limit/offset or cursor-based) for the quiz list endpoint.
- Add authorization logic to ensure that only the creator of a quiz can modify or delete it.

## Phase 4: Questions & Options
- Define `questions` and `options` table schemas, establishing relationships between quizzes, questions, and options.
- Create Pydantic schemas for managing questions and their corresponding options.
- Implement endpoints to add, update, and delete questions within a quiz.
- Implement endpoints to manage options for each question, ensuring at least one option is marked as correct.

## Phase 5: Quiz Taking Flow
- Define `attempts` and `attempt_answers` table schemas to track user progress.
- Implement a locking mechanism to prevent multiple active attempts for the same quiz by a user, or auto-expire incomplete attempts.
- Create a `POST /api/v1/quizzes/{id}/start` endpoint to initialize a new quiz attempt and record the `start_time`.
- Create a `POST /api/v1/attempts/{id}/submit` endpoint to save user answers, record the `end_time`, and trigger scoring.
- Implement logic to handle and track multiple attempts per user for a single quiz.

## Phase 6: Scoring System
- Define and implement the scoring strategy for questions with multiple correct answers (e.g., strict all-or-nothing vs. partial credit).
- Develop a service to calculate the score for a submitted quiz attempt based on the defined strategy.
- Store the final score in the `attempts` table upon submission.
- Create a `GET /api/v1/attempts/{id}/results` endpoint to return the user's score and a detailed breakdown of correct vs. incorrect answers.

## Phase 7: Attempt History
- Create a `GET /api/v1/users/me/attempts` endpoint to fetch a history of all attempts for the authenticated user.
- Implement pagination (e.g., limit/offset or cursor-based) for the attempt history endpoint.
- The response should include a summary of each attempt (quiz title, score, date).
- Allow users to view the detailed results of any past attempt via the `/api/v1/attempts/{id}/results` endpoint.

## Phase 8: Agent Integration (MCP)
- Design agent interface (input → structured quiz output)
- Integrate LLM provider (OpenAI / Qwen / etc.)
- Implement MCP/tool calling support
- Create quiz generation service
- Validate generated content before saving
- Add retry/fallback logic for bad generations

## Phase 9: Frontend Integration
- Initialize a new Next.js project with TypeScript.
- Create a dedicated service layer or API client for communicating with the FastAPI backend.
- Build reusable React components for displaying quizzes, questions, options, and results.
- Develop the main UI for listing quizzes, taking a quiz, and viewing history.
- Use a state management library (e.g., Zustand, Redux Toolkit) if needed to manage application state.

## Phase 10: Testing (TDD)
- Configure `pytest` for the FastAPI backend.
- Write unit tests for business logic (e.g., scoring, agent generation) and utility functions.
- Write integration tests for all API endpoints using a dedicated test database.
- Use `pytest-mock` to mock external services and dependencies.
- Aim for high test coverage and include tests for edge cases and error conditions.

## Phase 11: Documentation
- Leverage FastAPI's automatic OpenAPI (`/docs`) and ReDoc (`/redoc`) documentation.
- Enhance the generated documentation with detailed descriptions, examples, and status codes for each endpoint.
- Maintain a comprehensive `README.md` with clear setup, configuration, and deployment instructions.
- Write concise user guides for both Admins/Creators and Users/Takers.

## Phase 12: Security
- Implement strict input validation on all incoming data using Pydantic.
- Configure Cross-Origin Resource Sharing (CORS) to restrict API access to authorized frontend domains.
- Use HTTPS for all communication in production.
- Perform a security audit to identify and mitigate common vulnerabilities like SQL injection, XSS, and insecure direct object references.

## Phase 13: UI/UX Design
- Create wireframes and mockups to define the application's layout and user flow.
- Select a UI component library like `shadcn/ui` to ensure a consistent and modern design.
- Prioritize accessibility (a11y) by following WCAG guidelines.
- Gather user feedback throughout the development process to refine the user experience.

## Phase 14: Deployment
- Containerize the FastAPI backend and Next.js frontend using Docker.
- Define Kubernetes deployment and service configurations (YAML files).
- Set up a CI/CD pipeline (e.g., with GitHub Actions) to build Docker images and apply Kubernetes configurations.
- Deploy the application to a Kubernetes cluster (e.g., GKE, EKS, or a self-hosted cluster).
- Manage application secrets using Kubernetes Secrets.

## Phase 15: Improvements & Advanced Features
- Implement a feature to allow creators to set a limit on the number of attempts per quiz.
- Add analytics to track quiz completion rates, average scores, and user engagement.
- Optimize database queries and API response times using techniques like indexing and caching (e.g., with Redis).
- Introduce a "shuffled questions" option for quizzes to enhance replayability.

## Phase 16: Backend Architecture Pattern

The backend follows a layered architecture:

- Routers (API layer)
  - Handle HTTP requests/responses
  - Validate input (Pydantic schemas)
  - Call services

- Services (Business logic layer)
  - Contain core logic (auth, scoring, quiz generation)
  - Coordinate between repositories

- Repositories (Data access layer)
  - Handle database queries
  - Isolate ORM logic (SQLAlchemy)

Flow:
Router → Service → Repository → DB
app/
├── api/v1/routers/
│   ├── auth.py
│   ├── quizzes.py
│
├── services/
│   ├── auth_service.py
│   ├── quiz_service.py
│
├── repositories/
│   ├── user_repository.py
│   ├── quiz_repository.py
│
├── models/
├── schemas/
├── core/

## Frontend Experience Strategy
- Use modern UI principles (spacing, hierarchy, feedback)
- Prioritize engagement during quiz attempt (progress, timer, instant feedback)
- Use component-driven design
- Focus on responsiveness and accessibility
- Display username in navbar and user-facing areas
- Support user personalization (profile, settings)

## UI/UX Enhancement Goals
- Modern card-based layouts for quiz listings
- Smooth animations (hover effects, transitions)
- Improved typography and visual hierarchy
- Progress indicators and timers during quizzes
- Rich result summaries with visual feedback
- Cohesive color system (primary, secondary, accent)
- Dark mode support
- Meaningful empty states
- Loading skeletons for better perceived performance
- Mobile-first responsive design

## Phase 18: Frontend Home Page & Admin Panel
### Home Page
- Design and implement a modern landing page with hero section
- Add featured/quizzes section on homepage
- Create call-to-action sections (Get Started, Create Quiz)
- Implement testimonials or features showcase
- Add navigation to quiz listing and user dashboard
- Create footer with links and branding

### Admin Panel
- Create admin dashboard layout with sidebar navigation
- Build user management interface (list, edit, delete users)
- Implement quiz management interface for admins (view all quizzes, moderate content)
- Add analytics dashboard with charts (users, quizzes, attempts, scores)
- Create system settings page (configuration, feature flags)
- Implement role-based access control UI (admin-only routes)
- Add content moderation tools

### Agent Integration UI
- Create AI quiz generation interface with topic input
- Add real-time preview of generated quizzes
- Implement edit/save workflow for AI-generated content
- Add generation history and retry functionality
- Create loading states with progress indicators for AI generation

## Phase 19: Vector Database Integration
- [ ] Integrate Qdrant
- [ ] Implement text chunking
- [ ] Generate embeddings
- [ ] Store vectors
- [ ] Semantic search retrieval

## Phase 20: Lesson-Based Quiz Generation (RAG)
- [ ] Retrieve relevant chunks
- [ ] Inject into prompt
- [ ] Generate quiz from context

## Phase 21: Token Tracking
- [ ] Capture token usage from LLM
- [ ] Store in database
- [ ] Add token estimation fallback

## Phase 22: Analytics System
- [ ] Create analytics table
- [ ] Build cost tracking logic
- [ ] Build usage dashboard API