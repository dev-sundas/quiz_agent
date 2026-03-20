# UI/UX Wireframes & Design Specification

## Overview

This document outlines the UI/UX design specifications for Quiz Agent, including wireframes, component library choices, and design principles.

---

## 🎨 Design System

### Color Palette

#### Primary Colors
```
Primary:        #3B82F6 (Blue 500)
Primary Hover:  #2563EB (Blue 600)
Primary Light:  #DBEAFE (Blue 100)
Primary Dark:   #1E40AF (Blue 800)
```

#### Secondary Colors
```
Secondary:      #8B5CF6 (Violet 500)
Secondary Hover:#7C3AED (Violet 600)
Secondary Light:#EDE9FE (Violet 100)
```

#### Semantic Colors
```
Success:        #10B981 (Emerald 500)
Warning:        #F59E0B (Amber 500)
Error:          #EF4444 (Red 500)
Info:           #3B82F6 (Blue 500)
```

#### Neutral Colors
```
Gray 50:        #F9FAFB
Gray 100:       #F3F4F6
Gray 200:       #E5E7EB
Gray 300:       #D1D5DB
Gray 400:       #9CA3AF
Gray 500:       #6B7280
Gray 600:       #4B5563
Gray 700:       #374151
Gray 800:       #1F2937
Gray 900:       #111827
```

### Typography

#### Font Family
```
Primary: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif
Mono:    'Fira Code', 'Courier New', monospace
```

#### Font Sizes
```
xs:   0.75rem  (12px)
sm:   0.875rem (14px)
base: 1rem     (16px)
lg:   1.125rem (18px)
xl:   1.25rem  (20px)
2xl:  1.5rem   (24px)
3xl:  1.875rem (30px)
4xl:  2.25rem  (36px)
```

#### Font Weights
```
Normal:  400
Medium:  500
Semibold: 600
Bold:    700
```

### Spacing Scale
```
1:  0.25rem (4px)
2:  0.5rem  (8px)
3:  0.75rem (12px)
4:  1rem    (16px)
5:  1.25rem (20px)
6:  1.5rem  (24px)
8:  2rem    (32px)
10: 2.5rem  (40px)
12: 3rem    (48px)
16: 4rem    (64px)
```

### Border Radius
```
none: 0
sm:   0.125rem (2px)
md:   0.375rem (6px)
lg:   0.5rem   (8px)
xl:   0.75rem  (12px)
2xl:  1rem     (16px)
full: 9999px
```

### Shadows
```
sm:    0 1px 2px 0 rgba(0, 0, 0, 0.05)
md:    0 4px 6px -1px rgba(0, 0, 0, 0.1)
lg:    0 10px 15px -3px rgba(0, 0, 0, 0.1)
xl:    0 20px 25px -5px rgba(0, 0, 0, 0.1)
2xl:   0 25px 50px -12px rgba(0, 0, 0, 0.25)
inner: inset 0 2px 4px 0 rgba(0, 0, 0, 0.06)
```

---

## 📐 Page Wireframes

### 1. Homepage (Quiz Listing)

```
┌─────────────────────────────────────────────────────────────┐
│  [Logo] Quiz Agent     [Search]    [User Menu] ▼           │
│                                              [Create Quiz]  │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │              Hero Section                           │   │
│  │  "Test Your Knowledge"                              │   │
│  │  [Generate with AI] [Browse Quizzes]                │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  Filters: [All] [Popular] [Recent] [My Quizzes]            │
│                                                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │  Quiz Card 1 │  │  Quiz Card 2 │  │  Quiz Card 3 │     │
│  │  [Title]     │  │  [Title]     │  │  [Title]     │     │
│  │  [Desc...]   │  │  [Desc...]   │  │  [Desc...]   │     │
│  │  ⭐ 4.5  📝10│  │  ⭐ 4.2  📝15│  │  ⭐ 4.8  📝8 │     │
│  │  [Start]     │  │  [Start]     │  │  [Start]     │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│                                                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │  Quiz Card 4 │  │  Quiz Card 5 │  │  Quiz Card 6 │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│                                                             │
│           [Previous]  1  2  3  [Next]                       │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│  Footer: About | Privacy | Terms | Contact | GitHub         │
└─────────────────────────────────────────────────────────────┘
```

### 2. Quiz Detail Page

```
┌─────────────────────────────────────────────────────────────┐
│  [Logo] Quiz Agent     [Search]    [User Menu] ▼           │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ← Back to Quizzes                                          │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Quiz Title                                         │   │
│  │  Description of the quiz goes here...               │   │
│  │                                                     │   │
│  │  📝 20 questions  ⏱️ No time limit  👤 Creator     │   │
│  │                                                     │   │
│  │  [Start Quiz]  [Edit]  [Delete]                     │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  Questions Preview:                                         │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  1. What is the capital of France?                  │   │
│  │     ○ Paris  ○ London  ○ Berlin  ○ Madrid          │   │
│  └─────────────────────────────────────────────────────┘   │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  2. Which planet is known as the Red Planet?        │   │
│  │     ○ Venus  ○ Mars  ○ Jupiter  ○ Saturn           │   │
│  └─────────────────────────────────────────────────────┘   │
│  ... (+18 more questions)                                   │
│                                                             │
│  Your Attempts:                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Attempt #3 - Score: 18/20 (90%) - Jan 15, 2025    │   │
│  │  Attempt #2 - Score: 15/20 (75%) - Jan 10, 2025    │   │
│  │  Attempt #1 - Score: 12/20 (60%) - Jan 5, 2025     │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### 3. Quiz Taking Page

```
┌─────────────────────────────────────────────────────────────┐
│  Quiz: Python Basics                    Question 5 of 20    │
│  ─────────────────────────────────────────────────────────  │
│  [████████████████░░░░░░░░░░░░] 25%                        │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  What is the output of: print(type([]))             │   │
│  │                                                     │   │
│  │  ○ <class 'tuple'>                                  │   │
│  │  ● <class 'list'>                                   │   │
│  │  ○ <class 'dict'>                                   │   │
│  │  ○ <class 'array'>                                  │   │
│  │                                                     │   │
│  │  [← Previous]  [Flag for Review 🚩]  [Next →]      │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  Question Navigator:                                        │
│  ┌───┬───┬───┬───┬───┬───┬───┬───┬───┬───┐               │
│  │ 1 │ 2 │ 3 │ 4 │ 5 │ 6 │ 7 │ 8 │ 9 │10 │               │
│  ├───┼───┼───┼───┼───┼───┼───┼───┼───┼───┤               │
│  │ ✓ │ ✓ │ ✓ │ ✓ │ ● │ ○ │ ○ │ ○ │ ○ │ ○ │               │
│  └───┴───┴───┴───┴───┴───┴───┴───┴───┴───┘               │
│  ...                                                        │
│                                                             │
│  [Submit Quiz]                                              │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### 4. Results Page

```
┌─────────────────────────────────────────────────────────────┐
│  [Logo] Quiz Agent     [Search]    [User Menu] ▼           │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │                  Quiz Complete!                     │   │
│  │                                                     │   │
│  │              ╭─────────────╮                        │   │
│  │              │   18/20     │                        │   │
│  │              │    90%      │                        │   │
│  │              ╰─────────────╯                        │   │
│  │                                                     │   │
│  │  🎉 Excellent! You scored in the top 10%!          │   │
│  │                                                     │   │
│  │  Time: 5:32  |  Accuracy: 90%  |  Rank: #5         │   │
│  │                                                     │   │
│  │  [Retake Quiz]  [Share Result]  [Browse More]      │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  Detailed Results:                                          │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  ✅ Q1. Capital of France? Your answer: Paris       │   │
│  │  ✅ Q2. Red Planet? Your answer: Mars               │   │
│  │  ❌ Q3. Largest ocean? Your answer: Atlantic        │   │
│  │              Correct: Pacific                        │   │
│  │  ✅ Q4. H2O is? Your answer: Water                  │   │
│  │  ...                                                 │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  Performance Chart:                                         │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  [Bar chart showing score distribution]             │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### 5. Login/Register Page

```
┌─────────────────────────────────────────────────────────────┐
│  [Logo] Quiz Agent                                          │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│              ┌─────────────────────────┐                   │
│              │     Create Account      │                   │
│              │                         │                   │
│              │  Email *                │                   │
│              │  ┌───────────────────┐  │                   │
│              │  │ you@example.com   │  │                   │
│              │  └───────────────────┘  │                   │
│              │                         │                   │
│              │  Username *             │                   │
│              │  ┌───────────────────┐  │                   │
│              │  │ johndoe           │  │                   │
│              │  └───────────────────┘  │                   │
│              │                         │                   │
│              │  Password *             │                   │
│              │  ┌───────────────────┐  │                   │
│              │  │ ••••••••••        │  │                   │
│              │  └───────────────────┘  │                   │
│              │                         │                   │
│              │  Confirm Password *     │                   │
│              │  ┌───────────────────┐  │                   │
│              │  │ ••••••••••        │  │                   │
│              │  └───────────────────┘  │                   │
│              │                         │                   │
│              │  [Create Account]       │                   │
│              │                         │                   │
│              │  Already have account?  │                   │
│              │  [Sign In]              │                   │
│              └─────────────────────────┘                   │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### 6. User Dashboard

```
┌─────────────────────────────────────────────────────────────┐
│  [Logo] Quiz Agent     [Search]    [User Menu] ▼           │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Welcome back, John! 👋                                    │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Quick Stats                                        │   │
│  │  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐  │   │
│  │  │   25    │ │   18    │ │   85%   │ │   #12   │  │   │
│  │  │ Quizzes │ │ Attempts│ │ Avg     │ │ Rank    │  │   │
│  │  │ Taken   │ │ Made    │ │ Score   │ │         │  │   │
│  │  └─────────┘ └─────────┘ └─────────┘ └─────────┘  │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  Recent Activity:                                           │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  📝 Python Basics - 18/20 (90%) - 2 hours ago      │   │
│  │  📝 World History - 15/20 (75%) - 1 day ago        │   │
│  │  📝 Science Quiz - 20/20 (100%) - 3 days ago       │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  My Created Quizzes:                                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │  My Quiz 1   │  │  My Quiz 2   │  │  [+ New]     │     │
│  │  45 attempts │  │  23 attempts │  │  Create      │     │
│  │  [Edit]      │  │  [Edit]      │  │              │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 🧩 Component Library

### Recommended: shadcn/ui

**Why shadcn/ui:**
- Built on Radix UI primitives (accessible)
- Tailwind CSS styling
- Fully customizable
- Copy-paste components (no npm dependency)
- TypeScript support
- Dark mode ready

### Core Components Needed

#### Navigation
- [ ] Navbar
- [ ] Sidebar
- [ ] Breadcrumbs
- [ ] Pagination

#### Forms
- [ ] Text Input
- [ ] Password Input
- [ ] Select/Dropdown
- [ ] Radio Group
- [ ] Checkbox
- [ ] Button (primary, secondary, outline, ghost)
- [ ] Text Area

#### Feedback
- [ ] Alert/Toast
- [ ] Progress Bar
- [ ] Spinner/Loader
- [ ] Badge

#### Data Display
- [ ] Card
- [ ] Table
- [ ] List
- [ ] Avatar
- [ ] Tooltip

#### Overlays
- [ ] Dialog/Modal
- [ ] Dropdown Menu
- [ ] Popover

---

## 🎭 Animations & Transitions

### Timing Functions
```
ease-in-out: cubic-bezier(0.4, 0, 0.2, 1)
ease-out:    cubic-bezier(0, 0, 0.2, 1)
ease-in:     cubic-bezier(0.4, 0, 1, 1)
bounce:      cubic-bezier(0.68, -0.55, 0.265, 1.55)
```

### Duration
```
fast:   150ms
normal: 300ms
slow:   500ms
```

### Common Animations

#### Button Hover
```css
transition: all 0.2s ease-in-out;
transform: translateY(-1px);
box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
```

#### Card Hover
```css
transition: all 0.3s ease;
transform: translateY(-4px);
box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1);
```

#### Page Transition
```css
@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}
animation: fadeIn 0.3s ease-out;
```

#### Loading Skeleton
```css
@keyframes shimmer {
  0% { background-position: -200px 0; }
  100% { background-position: 200px 0; }
}
background: linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%);
background-size: 200px 100%;
animation: shimmer 1.5s infinite;
```

---

## 📱 Responsive Breakpoints

```
Mobile:     320px - 639px
Tablet:     640px - 1023px
Desktop:    1024px - 1439px
Large:      1440px+
```

### Mobile Considerations
- Touch targets minimum 44x44px
- Bottom navigation for primary actions
- Collapsible filters
- Swipe gestures for navigation
- Reduced animations for performance

---

## 🎯 User Flow Diagrams

### Quiz Taking Flow
```
[Browse Quizzes] → [Select Quiz] → [Start Quiz] → [Answer Questions]
                                                        ↓
[Share Result] ← [View Results] ← [Submit Quiz] ← [Review Answers]
     ↓
[Browse More] / [Retake]
```

### Quiz Creation Flow
```
[Dashboard] → [Create Quiz] → [Enter Details] → [Add Questions]
                                                      ↓
[Publish] ← [Preview] ← [Configure Options] ← [Write Question]
```

---

## 📝 Notes

- All interactive elements should have clear hover and active states
- Loading states should use skeletons, not spinners where possible
- Error messages should be helpful and actionable
- Success states should provide clear confirmation
- Empty states should include guidance and calls-to-action
