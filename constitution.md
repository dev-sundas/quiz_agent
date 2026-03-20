# Constitution: Guiding Principles

This document outlines the core principles and technology choices for the project. All development should adhere to these guidelines to ensure consistency, quality, and maintainability.

## 1. Agent Architecture: Model Context Protocol (MCP)

- **Core Principle**: All agent interactions with external systems will be governed by the **Model Context Protocol (MCP)**.
- **Definition**: MCP is a standardized interface that allows AI agents to interact with tools, services, and data sources in a structured and controlled way. It ensures agents perform real operations through defined tool interfaces rather than relying solely on text generation.
- **Agent Responsibilities in this System**:
    - Calling tools for generating quizzes and questions.
    - Retrieving from and storing structured data in the database.
    - Executing actions based on user or admin instructions.
- **Framework**: Agents will be developed using a framework that supports MCP, such as the OpenAI Agents SDK.

## 2. Backend Development
- **Framework**: Python + FastAPI
- **Database**: Neon (Managed PostgreSQL)
- **Development Methodology**: All features must be developed using Test-Driven Development (TDD).

## 3. Frontend Development
- **Framework**: Next.js
- **UI Components**: Use `shadcn/ui` for the component library.
- **Forms**: Manage forms using React Hook Form.
- **Schema Validation**: Use Zod for data validation on the frontend.
- **Code Organization**:
    - Keep TypeScript types in a dedicated `types.ts` (or similar) file.
    - Focus on building reusable, composable components.

## 4. General Practices
- **Structure**: Follow a consistent and predictable naming convention and folder structure.
- **Modularity**: Keep all code, not just agents, modular and reusable.
- **Dependency Management**: Use `uv` for installing and managing Python dependencies.