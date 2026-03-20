# Project Specification: Quiz Agent

## 1. Introduction

This document outlines the project specification for the Quiz Agent, a web-based application for creating, managing, and taking quizzes. This document expands upon the principles outlined in the `constitution.md` file.

## 2. User Roles

-   **Admin/Creator**: A user who guides a reusable agent to manage quizzes.
-   **User/Taker**: A user who can take quizzes and view their results.

## 3. Features

### 3.1. User Authentication

-   A reusable agent will handle user sign up and login.
-   Authentication will be handled by the FastAPI backend.
-   Admins/Creators will have a special role granting them access to quiz management features.

### 3.2. Quiz Management (Admin/Creator)

-   A reusable agent will perform quiz management tasks (Create, Read, Update, Delete) based on guidance from the Admin.
-   **Create Quiz**: The agent will create new quizzes with a title, description, and a set of questions.
-   **Add Questions**: The agent will add multiple-choice questions to a quiz. Each question will have a text and a set of options, with one or more correct options.
-   **Edit Quiz**: The agent will modify existing quizzes, including adding, removing, or editing questions.
-   **Delete Quiz**: The agent will delete quizzes.
-   **List Quizzes**: The agent will list all created quizzes.

### 3.3. Quiz Taking (User/Taker)

-   **List Available Quizzes**: Users can see a list of all available quizzes.
-   **Take a Quiz**: Users can select a quiz and answer the questions.
-   **Submit Quiz**: After answering all questions, users can submit the quiz for grading.

### 3.4. Scoring and Results

-   The backend will automatically grade the submitted quizzes.
-   Users can view their score and the correct answers after completing a quiz.
-   Users can see a history of their past quiz attempts.

### 3.5. Quiz Attempts and History

-   Users can attempt a quiz multiple times.
-   Each attempt will be stored with a unique attempt number.
-   The system will track answers per question for each attempt.
-   Users can review past attempts, including selected answers and correct answers.
-   Each quiz may optionally limit the number of attempts per user.
-   Each attempt records start and end time for analytics.

### 3.6. AI Quiz Generation (Agent)

- Admin can generate quizzes using natural language prompts
- System will use an agent to:
  - Generate quiz title, description
  - Generate questions and options
  - Mark correct answers
- Admin can review and edit generated content before saving

#### Example Flow:
1. Admin clicks "Generate Quiz"
2. Inputs prompt (e.g., "Create a Python basics quiz")
3. Agent generates structured quiz
4. Admin approves → saved to database

### 3.7. Enhanced AI Quiz Generation

- Generate quizzes from:
  - Topic
  - Full lesson (long text)
- Difficulty levels:
  - Easy
  - Medium
  - Hard

### 3.8. Vector Search (RAG)

- Lessons are chunked and embedded
- Stored in Qdrant vector database
- Retrieved using semantic search
- Used as context for quiz generation

### 3.9. Token Tracking

- Track tokens used per request:
  - Prompt tokens
  - Completion tokens
  - Total tokens
- Store token usage in database

### 3.10. Analytics (Future Ready)

- Cost analytics (tokens usage)
- User activity tracking
- Quiz performance metrics
- Usage dashboards

## 4. Technical Stack

As per the `constitution.md`:

### Backend

-   **Framework**: Python + FastAPI
-   **Database**: Neon
-   **Development Methodology**: Test-Driven Development (TDD)
-   **Architecture**: Agent-based, governed by the Model Context Protocol (MCP).

### Frontend

-   **Framework**: Next.js
-   **Forms**: React Hook Form with shadcn/ui
-   **Schema Validation**: Zod
-   **Code Organization**: Types in a separate file, reusable components and agents.

## 5. Data Model

The following is a preliminary data model for the Neon database.

### `users` table

| Column      | Type        | Constraints      |
|-------------|-------------|------------------|
| `id`        | `SERIAL`    | `PRIMARY KEY`    |
| `username`  | `VARCHAR(50)` | `UNIQUE`, `NOT NULL` |
| `password`  | `VARCHAR(255)`| `NOT NULL`       |
| `role`      | `VARCHAR(20)` | `NOT NULL`       |
| `created_at`| `TIMESTAMP` | `DEFAULT NOW()`  |

### `quizzes` table

| Column      | Type        | Constraints      |
|-------------|-------------|------------------|
| `id`        | `SERIAL`    | `PRIMARY KEY`    |
| `title`     | `VARCHAR(255)`| `NOT NULL`       |
| `description`| `TEXT`      |                  |
| `creator_id`| `INTEGER`   | `FOREIGN KEY (users.id)` |
| `created_at`| `TIMESTAMP` | `DEFAULT NOW()`  |

### `questions` table

| Column      | Type        | Constraints      |
|-------------|-------------|------------------|
| `id`        | `SERIAL`    | `PRIMARY KEY`    |
| `quiz_id`   | `INTEGER`   | `FOREIGN KEY (quizzes.id)` |
| `text`      | `TEXT`      | `NOT NULL`       |
| `created_at`| `TIMESTAMP` | `DEFAULT NOW()`  |

### `options` table

| Column      | Type        | Constraints      |
|-------------|-------------|------------------|
| `id`        | `SERIAL`    | `PRIMARY KEY`    |
| `question_id`| `INTEGER`   | `FOREIGN KEY (questions.id)` |
| `text`      | `TEXT`      | `NOT NULL`       |
| `is_correct`| `BOOLEAN`   | `NOT NULL`       |

### `attempts` table

| Column         | Type        | Constraints      |
|----------------|-------------|------------------|
| `id`           | `SERIAL`    | `PRIMARY KEY`    |
| `quiz_id`      | `INTEGER`   | `FOREIGN KEY (quizzes.id)` |
| `user_id`      | `INTEGER`   | `FOREIGN KEY (users.id)` |
| `score`        | `INTEGER`   | `NOT NULL`       |
| `attempt_number`| `INTEGER`   | `NOT NULL`       |
| `start_time`   | `TIMESTAMP` | `NOT NULL`       |
| `end_time`     | `TIMESTAMP` | `NOT NULL`       |
| `submitted_at` | `TIMESTAMP` | `DEFAULT NOW()`  |

### `attempt_answers` table

| Column        | Type      | Constraints                  |
| ------------- | --------- | ---------------------------- |
| `id`          | `SERIAL`  | `PRIMARY KEY`                |
| `attempt_id`  | `INTEGER` | `FOREIGN KEY (attempts.id)`  |
| `question_id` | `INTEGER` | `FOREIGN KEY (questions.id)` |
| `option_id`   | `INTEGER` | `FOREIGN KEY (options.id)`   |
## 6. API Design (Initial Draft)

The following endpoints define the initial contract between frontend and backend. These may evolve as the system grows.

### Authentication
- POST /auth/login
- POST /auth/register

### Quiz Management
- POST /quizzes/create
- GET /quizzes
- PUT /quizzes/{id}
- DELETE /quizzes/{id}

### Quiz Attempts
- POST /attempts/start
- POST /attempts/submit
- GET /attempts/history

## 7. Deployment Architecture (High-Level)

- The application will be containerized using Docker.
- Services (FastAPI backend, Next.js frontend) will be deployed using Kubernetes.
- Kubernetes will manage scaling, service discovery, and resilience.
- A managed database (Neon) will be used externally.

## 8. UI/UX Standards

### 8.1. Icon Library

**All icons in the application MUST use Lucide React icons.**

- **Library**: `lucide-react`
- **Installation**: Already included in project dependencies
- **Usage**: Import icons from `'lucide-react'`
- **DO NOT use**: Emoji icons (❌ 📝 ✅ 🎉), SVG icons, or icon fonts

**Example:**
```tsx
// ✅ CORRECT - Use Lucide icons
import { BookOpen, Users, CheckCircle } from 'lucide-react';

<BookOpen className="w-6 h-6" />
<Users className="w-5 h-5" />

// ❌ WRONG - Do NOT use emoji
📝 Quiz Agent
✅
🎉
```

**Rationale:**
- Consistent visual design across the application
- Professional appearance
- Better accessibility support
- Consistent sizing and styling
- Dark mode compatibility
- Better performance than loading multiple SVG files

### 8.2. Component Design

- Use modern card-based layouts with proper spacing
- Implement smooth transitions and hover effects
- Support both light and dark themes
- Follow accessibility guidelines (WCAG)
- Use consistent color system (primary, secondary, accent)

### 8.3. Responsive Design

- Mobile-first approach
- Breakpoints: sm (640px), md (768px), lg (1024px), xl (1280px)
- All components must be responsive
- Test on multiple device sizes