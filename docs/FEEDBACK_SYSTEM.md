# User Feedback Collection System

This document outlines the strategy and implementation for collecting user feedback to improve Quiz Agent.

---

## 📋 Feedback Collection Methods

### 1. In-App Feedback Widget

#### Implementation
Add a feedback button accessible from every page.

```tsx
// components/FeedbackWidget.tsx
'use client';

import { useState } from 'react';

export function FeedbackWidget() {
  const [isOpen, setIsOpen] = useState(false);

  return (
    <>
      <button
        onClick={() => setIsOpen(true)}
        className="fixed bottom-4 right-4 bg-blue-600 text-white px-4 py-2 rounded-lg shadow-lg hover:bg-blue-700 transition"
        aria-label="Open feedback form"
      >
        💬 Feedback
      </button>

      {isOpen && (
        <FeedbackModal onClose={() => setIsOpen(false)} />
      )}
    </>
  );
}
```

#### Feedback Form Fields
- **Feedback Type**: Bug Report / Feature Request / General Feedback
- **Rating**: 1-5 stars
- **Description**: Text area for detailed feedback
- **Screenshot**: Optional file upload
- **Email**: Optional (for follow-up)
- **Page Context**: Automatically captured

---

### 2. Post-Quiz Feedback

After completing a quiz, ask for quick feedback.

```tsx
// components/QuizFeedback.tsx
export function QuizFeedback({ quizId }: { quizId: number }) {
  const [rating, setRating] = useState(0);
  const [submitted, setSubmitted] = useState(false);

  const handleSubmit = async () => {
    await fetch('/api/feedback', {
      method: 'POST',
      body: JSON.stringify({
        type: 'quiz_rating',
        quiz_id: quizId,
        rating,
      }),
    });
    setSubmitted(true);
  };

  if (submitted) {
    return <div>Thanks for your feedback!</div>;
  }

  return (
    <div>
      <p>How was this quiz?</p>
      <div className="flex gap-2">
        {[1, 2, 3, 4, 5].map((star) => (
          <button
            key={star}
            onClick={() => setRating(star)}
            className="text-2xl hover:scale-110"
          >
            {star <= rating ? '⭐' : '☆'}
          </button>
        ))}
      </div>
      <button onClick={handleSubmit}>Submit</button>
    </div>
  );
}
```

---

### 3. NPS Survey (Net Promoter Score)

Quarterly survey asking the key question:

> "How likely are you to recommend Quiz Agent to a friend or colleague?"

**Scale:** 0-10

**Classification:**
- **Promoters (9-10)**: Loyal enthusiasts
- **Passives (7-8)**: Satisfied but unenthusiastic
- **Detractors (0-6)**: Unhappy customers

**NPS Score** = % Promoters - % Detractors

---

### 4. Exit Intent Survey

Trigger when user is about to leave the site.

```tsx
// hooks/useExitIntent.ts
export function useExitIntent(callback: () => void) {
  useEffect(() => {
    const handleMouseLeave = (e: MouseEvent) => {
      if (e.clientY <= 0) {
        callback();
      }
    };

    document.addEventListener('mouseleave', handleMouseLeave);
    return () => document.removeEventListener('mouseleave', handleMouseLeave);
  }, [callback]);
}
```

**Survey Questions:**
- "What nearly stopped you from using Quiz Agent today?"
- "What could we improve?"

---

### 5. User Interviews

Recruit users for 1:1 interviews.

#### Recruitment Criteria
- New users (first week)
- Power users (10+ quizzes)
- Churned users (haven't returned in 30 days)

#### Interview Topics
- First impressions
- Pain points
- Feature requests
- Comparison with alternatives

---

## 📊 Feedback Database Schema

```sql
CREATE TABLE feedback (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    type VARCHAR(50) NOT NULL, -- 'bug', 'feature', 'rating', 'nps'
    rating INTEGER, -- 1-5 or 0-10
    title VARCHAR(200),
    description TEXT,
    page_url VARCHAR(500),
    user_agent TEXT,
    screenshot_url VARCHAR(500),
    status VARCHAR(50) DEFAULT 'pending', -- 'pending', 'reviewed', 'implemented', 'wont_fix'
    created_at TIMESTAMP DEFAULT NOW(),
    reviewed_at TIMESTAMP,
    reviewed_by INTEGER REFERENCES users(id)
);

CREATE INDEX idx_feedback_type ON feedback(type);
CREATE INDEX idx_feedback_status ON feedback(status);
CREATE INDEX idx_feedback_created ON feedback(created_at);
```

---

## 🔧 API Endpoints

### Submit Feedback

```
POST /api/v1/feedback
Authorization: Bearer <token>

Request:
{
  "type": "feature",
  "rating": 5,
  "title": "Add quiz timer",
  "description": "It would be great to have optional timers for quizzes",
  "page_url": "/quizzes/123"
}

Response:
{
  "id": 456,
  "status": "pending",
  "message": "Thank you for your feedback!"
}
```

### Get Feedback (Admin)

```
GET /api/v1/admin/feedback?type=feature&status=pending
Authorization: Bearer <admin_token>

Response:
{
  "feedback": [...],
  "total": 50,
  "page": 1
}
```

### Update Feedback Status (Admin)

```
PATCH /api/v1/admin/feedback/{id}
Authorization: Bearer <admin_token>

Request:
{
  "status": "implemented",
  "admin_note": "Added in v1.5.0"
}
```

---

## 📈 Feedback Analysis

### Categorization

| Category | Description | Priority |
|----------|-------------|----------|
| Bug - Critical | Site broken, data loss | P0 |
| Bug - Major | Feature broken, workaround exists | P1 |
| Bug - Minor | Visual issue, typo | P2 |
| Feature - High | Frequently requested | P1 |
| Feature - Medium | Nice to have | P2 |
| Feature - Low | Edge case | P3 |
| Feedback - Positive | Praise, testimonials | - |
| Feedback - Negative | Usability issues | P2 |

### Weekly Review Process

1. **Collect**: Gather all feedback from the week
2. **Categorize**: Tag by type and priority
3. **Prioritize**: Select top issues for next sprint
4. **Respond**: Reply to users who provided contact info
5. **Track**: Update status in feedback tracker

---

## 🎯 Success Metrics

### Quantitative Metrics
- **Response Rate**: % of users who provide feedback
- **NPS Score**: Target > 50
- **CSAT**: Customer Satisfaction (target > 4.0/5.0)
- **Feedback Volume**: Trends over time
- **Resolution Time**: Average time to address feedback

### Qualitative Metrics
- Common themes in feedback
- Sentiment analysis trends
- Feature request patterns

---

## 🔒 Privacy Considerations

### Data Collection
- Only collect necessary information
- Allow anonymous feedback
- Don't collect sensitive data
- Comply with GDPR/privacy regulations

### Data Retention
- Keep feedback for 2 years
- Allow users to request deletion
- Anonymize for analysis

---

## 📣 Closing the Loop

### Responding to Feedback

**For Bug Reports:**
```
Hi [Name],

Thank you for reporting this issue. We've identified the problem and 
are working on a fix. We'll update you when it's resolved.

Ticket: #1234
Estimated Fix: [Date]

Best,
Quiz Agent Team
```

**For Feature Requests:**
```
Hi [Name],

Thanks for suggesting this feature! We've added it to our roadmap 
and will consider it for an upcoming release.

You can track progress here: [Link]

Best,
Quiz Agent Team
```

**When Feature is Implemented:**
```
Hi [Name],

Great news! The feature you suggested is now live. Thanks for 
helping make Quiz Agent better!

Try it here: [Link]

Best,
Quiz Agent Team
```

---

## 🛠️ Implementation Checklist

### Phase 1: Basic Feedback
- [ ] Add feedback widget to layout
- [ ] Create feedback submission API
- [ ] Set up feedback database table
- [ ] Create admin feedback view

### Phase 2: Enhanced Collection
- [ ] Add post-quiz rating
- [ ] Implement NPS survey
- [ ] Add exit intent detection
- [ ] Enable screenshot capture

### Phase 3: Analysis & Response
- [ ] Build feedback dashboard
- [ ] Add categorization tools
- [ ] Implement email notifications
- [ ] Create feedback reports

### Phase 4: Integration
- [ ] Connect to project management (Jira, Linear)
- [ ] Set up automated workflows
- [ ] Create public roadmap
- [ ] Implement changelog

---

## 📚 Resources

- [Hotjar](https://hotjar.com/) - Feedback and analytics
- [Typeform](https://typeform.com/) - Beautiful surveys
- [Canny](https://canny.io/) - Feature request tracking
- [UserVoice](https://uservoice.com/) - Feedback management
