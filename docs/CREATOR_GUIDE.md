# Admin & Creator User Guide

Welcome to Quiz Agent! This guide is for users with **creator** or **admin** roles who want to create and manage quizzes.

## Table of Contents

1. [Getting Started](#getting-started)
2. [Creating Quizzes](#creating-quizzes)
3. [Managing Quizzes](#managing-quizzes)
4. [AI Quiz Generation](#ai-quiz-generation)
5. [Viewing Analytics](#viewing-analytics)
6. [User Management (Admin Only)](#user-management-admin-only)

---

## Getting Started

### Register as a Creator

To create quizzes, you need a creator account. Contact an administrator to upgrade your account, or register with the creator role if self-registration is enabled.

### Login

1. Navigate to the login page
2. Enter your email and password
3. Click "Sign In"

---

## Creating Quizzes

### Manual Quiz Creation

1. **Navigate to Create Quiz**
   - Click "Create Quiz" in the navigation menu

2. **Enter Quiz Details**
   - **Title**: Enter a descriptive title (required)
   - **Description**: Add a brief description of the quiz topic

3. **Add Questions**
   - Click "Add Question"
   - Enter the question text
   - Add at least 2 options
   - Mark the correct answer(s)
   - Click "Save Question"

4. **Publish Quiz**
   - Review all questions
   - Click "Publish" to make the quiz available

### AI-Powered Quiz Generation

Quiz Agent can automatically generate quizzes using AI:

1. **Click "Generate with AI"**
2. **Enter Topic**: Describe the subject (e.g., "Python Programming", "World War II")
3. **Set Question Count**: Choose 5-20 questions
4. **Review Generated Content**: AI-generated quizzes should be reviewed for accuracy
5. **Edit if Needed**: Modify any questions or options
6. **Publish**: Make the quiz available

**Tips for AI Generation:**
- Be specific with topics ("Python lists and dictionaries" vs "Python")
- Start with fewer questions (5-10) to test quality
- Always review AI-generated content before publishing

---

## Managing Quizzes

### View Your Quizzes

1. Go to "My Quizzes" in the navigation
2. See all quizzes you've created
3. Filter by status (published, draft)

### Edit a Quiz

1. Click on the quiz title
2. Click "Edit" button
3. Modify title, description, or questions
4. Click "Save Changes"

**Note**: You can only edit quizzes you created (unless you're an admin)

### Delete a Quiz

⚠️ **Warning**: This action is permanent!

1. Go to the quiz details page
2. Click "Delete Quiz"
3. Confirm deletion

This will remove:
- The quiz itself
- All questions and options
- All user attempts and scores

### Quiz Permissions

| Action | Creator | Admin |
|--------|---------|-------|
| Create quizzes | ✅ | ✅ |
| Edit own quizzes | ✅ | ✅ |
| Edit any quiz | ❌ | ✅ |
| Delete own quizzes | ✅ | ✅ |
| Delete any quiz | ❌ | ✅ |
| Generate with AI | ✅ | ✅ |

---

## AI Quiz Generation

### Best Practices

**Good Topics:**
- "Basic Python data types"
- "European capitals"
- "Photosynthesis process"
- "JavaScript array methods"

**Vague Topics (avoid):**
- "Science"
- "History"
- "Programming"

### Question Types

The AI generates multiple-choice questions with:
- One correct answer
- Three plausible distractors
- Clear, unambiguous wording

### Quality Control

Always review AI-generated quizzes:
1. Check factual accuracy
2. Verify correct answers are marked
3. Ensure distractors are plausible but clearly wrong
4. Remove or edit ambiguous questions

---

## Viewing Analytics

### Quiz Performance

View how users are performing on your quizzes:

1. Go to "My Quizzes"
2. Click on a quiz
3. View "Analytics" tab

**Metrics Available:**
- Total attempts
- Average score
- Pass rate
- Most missed questions

### Attempt History

See all attempts for your quizzes:
- Who took the quiz
- When they took it
- Their score
- Time taken

---

## User Management (Admin Only)

### View All Users

Admins can see all registered users:
1. Go to "Admin" → "Users"
2. View user list with roles and registration dates

### Change User Roles

1. Click on a user
2. Click "Edit Role"
3. Select new role (user, creator, admin)
4. Save changes

### Deactivate Users

If needed, admins can deactivate accounts:
1. Go to user details
2. Click "Deactivate Account"
3. User will be logged out and unable to login

---

## Tips for Creating Great Quizzes

### Question Writing

✅ **Do:**
- Write clear, concise questions
- Use plausible distractors
- Test your quiz before publishing
- Keep questions focused on one concept

❌ **Don't:**
- Use "all of the above" or "none of the above"
- Write trick questions
- Include multiple concepts in one question
- Use ambiguous language

### Quiz Structure

- **5-10 questions**: Quick knowledge check
- **10-20 questions**: Standard quiz
- **20+ questions**: Comprehensive assessment

### Difficulty Levels

Mix difficulty levels for better engagement:
- 30% Easy (basic recall)
- 50% Medium (application)
- 20% Hard (analysis/synthesis)

---

## Troubleshooting

### Can't Create Quizzes?

- Verify your role is "creator" or "admin"
- Contact an administrator if you need a role upgrade

### AI Generation Failed?

- Check your API key is configured
- Try a more specific topic
- Reduce the number of questions
- Contact support if issue persists

### Quiz Not Showing Up?

- Ensure quiz is published (not draft)
- Check for any validation errors
- Refresh the page

---

## Need Help?

- Check the [API Documentation](/docs)
- Contact support
- Review the main [README](README.md)
