# Project Tasks: Quiz Agent

## Phase 1: Project Setup
- [x] Initialize FastAPI project with a modular directory structure (`/api/v1`, `/models`, `/schemas`, `/core`).
- [x] Install core dependencies: `fastapi`, `uvicorn`, `sqlalchemy`, `psycopg2-binary`, `pydantic[email]`.
- [x] Configure Neon database connection and manage credentials securely using environment variables.
- [x] Implement environment variable loading with Pydantic's `BaseSettings` for robust configuration.

## Phase 2: Authentication System
- [x] Design the `users` table schema with fields for `username`, `hashed_password`, and `role`.
- [x] Implement password hashing and verification using `passlib` with `bcrypt`.
- [x] Create a `/api/v1/auth/register` endpoint for new user creation with validation.
- [x] Design a JWT strategy including access and refresh tokens.
- [x] Store refresh tokens in a database table or Redis for enhanced security.
- [x] Create a `/api/v1/auth/login` endpoint to authenticate users and issue JWTs.
- [x] Create a `/api/v1/auth/refresh` endpoint to issue new access tokens using refresh tokens.
- [x] Implement token invalidation on logout or password change.
- [x] Implement dependency-based authentication middleware (`Depends`) to verify JWTs and protect endpoints.
- [x] Add role-based access control to restrict access to creator-only features.

## Phase 3: Quiz Core (CRUD)
- [x] Define the `quizzes` table schema, linking to the `users` table via a `creator_id`.
- [x] Create Pydantic schemas for quiz creation, updates, and API responses.
- [x] Implement RESTful APIs for quizzes: `POST /api/v1/quizzes`, `GET /api/v1/quizzes`, `GET /api/v1/quizzes/{id}`, `PUT /api/v1/quizzes/{id}`, `DELETE /api/v1/quizzes/{id}`.
- [x] Implement pagination (e.g., limit/offset or cursor-based) for the quiz list endpoint.
- [x] Add authorization logic to ensure that only the creator of a quiz can modify or delete it.

## Phase 4: Questions & Options
- [x] Define `questions` and `options` table schemas, establishing relationships between quizzes, questions, and options.
- [x] Create Pydantic schemas for managing questions and their corresponding options.
- [x] Implement endpoints to add, update, and delete questions within a quiz.
- [x] Implement endpoints to manage options for each question, ensuring at least one option is marked as correct.

## Phase 5: Quiz Taking Flow
- [x] Define `attempts` and `attempt_answers` table schemas to track user progress.
- [x] Implement a locking mechanism to prevent multiple active attempts for the same quiz by a user, or auto-expire incomplete attempts.
- [x] Create a `POST /api/v1/quizzes/{id}/start` endpoint to initialize a new quiz attempt and record the `start_time`.
- [x] Create a `POST /api/v1/attempts/{id}/submit` endpoint to save user answers, record the `end_time`, and trigger scoring.
- [x] Implement logic to handle and track multiple attempts per user for a single quiz.

## Phase 6: Scoring System
- [x] Define and implement the scoring strategy for questions with multiple correct answers (e.g., strict all-or-nothing vs. partial credit).
- [x] Develop a service to calculate the score for a submitted quiz attempt based on the defined strategy.
- [x] Store the final score in the `attempts` table upon submission.
- [x] Create a `GET /api/v1/attempts/{id}/results` endpoint to return the user's score and a detailed breakdown of correct vs. incorrect answers.

## Phase 7: Attempt History
- [x] Create a `GET /api/v1/users/me/attempts` endpoint to fetch a history of all attempts for the authenticated user.
- [x] Implement pagination (e.g., limit/offset or cursor-based) for the attempt history endpoint.
- [x] The response should include a summary of each attempt (quiz title, score, date).
- [x] Allow users to view the detailed results of any past attempt via the `/api/v1/attempts/{id}/results` endpoint.

## Phase 8: Agent Integration
- [x] Define quiz generation prompt template
- [x] Create agent service module
- [x] Integrate LLM API
- [x] Implement structured output parsing (JSON)
- [x] Validate generated quiz data
- [x] Create endpoint: POST /api/v1/quizzes/generate
- [x] Connect frontend "Generate" button to API
- [x] Add loading + preview UI

## Phase 9: Frontend Integration
- [x] Initialize a new Next.js project with TypeScript.
- [x] Create a dedicated service layer or API client for communicating with the FastAPI backend.
- [x] Build reusable React components for displaying quizzes, questions, options, and results.
- [x] Develop the main UI for listing quizzes, taking a quiz, and viewing history.
- [x] Use a state management library (e.g., Zustand, Redux Toolkit) if needed to manage application state.

## Phase 10: Testing (TDD)
- [x] Configure `pytest` for the FastAPI backend.
- [x] Write unit tests for business logic (e.g., scoring, agent generation) and utility functions.
- [x] Write integration tests for all API endpoints using a dedicated test database.
- [x] Use `pytest-mock` to mock external services and dependencies.
- [x] Aim for high test coverage and include tests for edge cases and error conditions.

## Phase 11: Documentation
- [x] Leverage FastAPI's automatic OpenAPI (`/docs`) and ReDoc (`/redoc`) documentation.
- [x] Enhance the generated documentation with detailed descriptions, examples, and status codes for each endpoint.
- [x] Maintain a comprehensive `README.md` with clear setup, configuration, and deployment instructions.
- [x] Write concise user guides for both Admins/Creators and Users/Takers.

## Phase 12: Security
- [x] Implement strict input validation on all incoming data using Pydantic.
- [x] Configure Cross-Origin Resource Sharing (CORS) to restrict API access to authorized frontend domains.
- [x] Use HTTPS for all communication in production.
- [x] Perform a security audit to identify and mitigate common vulnerabilities like SQL injection, XSS, and insecure direct object references.

## Phase 13: UI/UX Design
- [x] Create wireframes and mockups to define the application's layout and user flow.
- [x] Select a UI component library like `shadcn/ui` to ensure a consistent and modern design.
- [x] Prioritize accessibility (a11y) by following WCAG guidelines.
- [x] Gather user feedback throughout the development process to refine the user experience.

## Phase 14: Deployment
- [ ] Containerize the FastAPI backend and Next.js frontend using Docker.
- [ ] Define Kubernetes deployment and service configurations (YAML files).
- [ ] Set up a CI/CD pipeline (e.g., with GitHub Actions) to build Docker images and apply Kubernetes configurations.
- [ ] Deploy the application to a Kubernetes cluster (e.g., GKE, EKS, or a self-hosted cluster).
- [ ] Manage application secrets using Kubernetes Secrets.

## Phase 15: Improvements & Advanced Features
- [x] Implement a feature to allow creators to set a limit on the number of attempts per quiz.
- [x] Add analytics to track quiz completion rates, average scores, and user engagement.
- [x] Optimize database queries and API response times using techniques like indexing and caching (e.g., with Redis).
- [x] Introduce a "shuffled questions" option for quizzes to enhance replayability.

## Phase 16: Backend Architecture Pattern
- [x] Refactor existing API endpoints into `app/api/v1/routers/`.
- [x] Create `app/services/` directory for business logic.
- [x] Create `app/repositories/` directory for data access logic.
- [x] Move user-related database operations to `app/repositories/user_repository.py`.
- [x] Move authentication business logic to `app/services/auth_service.py`.
- [x] Update `app/api/v1/routers/auth.py` to use `auth_service.py`.
- [x] Update `app/core/dependencies.py` to use `user_repository.py`.
- [x] Update `app/main.py` to reflect new router paths.
- [x] Ensure all new files adhere to the layered architecture (Router -> Service -> Repository -> DB).

## Phase 17: UI/UX Enhancement
- [x] Add username field to registration form
- [x] Display username in navbar and user profile
- [x] Redesign quiz listing page with modern card layout
- [x] Add animations (hover effects, transitions)
- [x] Improve typography and spacing
- [x] Add progress indicators during quiz attempt
- [x] Add timer UI for quizzes
- [x] Show result summary with charts (score, correct/incorrect)
- [x] Improve color system (primary, secondary, accent)
- [x] Add dark mode support
- [x] Add empty states (no quizzes, no attempts)
- [x] Add loading skeletons instead of spinners
- [x] Improve mobile responsiveness

## Phase 18: Frontend Home Page & Admin Panel
### Home Page
- [x] Design and implement a modern landing page with hero section
- [x] Add featured/quizzes section on homepage
- [x] Create call-to-action sections (Get Started, Create Quiz)
- [x] Implement testimonials or features showcase
- [x] Add navigation to quiz listing and user dashboard
- [x] Create footer with links and branding

### Admin Panel
- [x] Create admin dashboard layout with sidebar navigation
- [x] Build user management interface (list, edit, delete users)
- [x] Implement quiz management interface for admins (view all quizzes, moderate content)
- [x] Add analytics dashboard with charts (users, quizzes, attempts, scores)
- [x] Create system settings page (configuration, feature flags)
- [x] Implement role-based access control UI (admin-only routes)
- [x] Add content moderation tools

### Agent Integration UI
- [x] Create AI quiz generation interface with topic input
- [x] Add real-time preview of generated quizzes
- [x] Implement edit/save workflow for AI-generated content
- [x] Add generation history and retry functionality
- [x] Create loading states with progress indicators for AI generation

## Phase 19: Qdrant Integration
- [x] Setup Qdrant
- [x] Create collection
- [x] Implement chunking
- [x] Generate embeddings
- [x] Store vectors
- [x] Implement search

## Phase 20: Lesson Upload
- [x] Create `/lessons` API
- [x] Chunk lesson
- [x] Store in Qdrant

## Phase 21: RAG Quiz Generation
- [ ] Retrieve relevant chunks
- [ ] Inject into prompt
- [ ] Generate quiz

## Phase 22: Token Tracking
- [x] Capture prompt tokens
- [x] Capture completion tokens
- [x] Store total tokens
- [x] Save per quiz generation

## Phase 23: Analytics
- [x] Create analytics table
- [x] Build cost tracking logic
- [x] Build usage dashboard API