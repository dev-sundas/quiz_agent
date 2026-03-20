# Accessibility (A11y) Guidelines

This document outlines accessibility standards and implementation guidelines for Quiz Agent.

---

## 📋 WCAG 2.1 Compliance Level: AA

Quiz Agent aims to meet WCAG 2.1 Level AA standards for web accessibility.

---

## 🎨 Perceivable

### 1.1 Text Alternatives

**All non-text content has text alternatives.**

#### Implementation Checklist
- [ ] All images have `alt` attributes
- [ ] Icons have `aria-label` or `aria-hidden`
- [ ] Form inputs have associated labels
- [ ] Error messages are associated with inputs

```tsx
// ✅ Good
<img src="quiz-icon.png" alt="Quiz icon" />
<button aria-label="Close dialog">✕</button>
<label htmlFor="email">Email</label>
<input id="email" type="email" aria-describedby="email-error" />
<span id="email-error">Invalid email format</span>

// ❌ Bad
<img src="quiz-icon.png" />
<button>✕</button>
<input type="email" />
```

### 1.2 Time-based Media

**Alternatives for time-based media.**

#### Implementation
- [ ] Video content has captions
- [ ] Audio content has transcripts
- [ ] No auto-playing media with sound

### 1.3 Adaptable

**Content can be presented in different ways.**

#### Implementation Checklist
- [ ] Proper heading hierarchy (h1 → h2 → h3)
- [ ] Lists use proper `<ul>`, `<ol>`, `<li>` elements
- [ ] Tables have `<th>` headers with `scope`
- [ ] Forms group related fields with `<fieldset>` and `<legend>`

```tsx
// ✅ Good heading structure
<h1>Quiz Agent</h1>
  <h2>Available Quizzes</h2>
    <h3>Python Basics</h3>
    <h3>JavaScript Fundamentals</h3>
  <h2>Your Progress</h2>

// ✅ Good table
<table>
  <thead>
    <tr>
      <th scope="col">Quiz</th>
      <th scope="col">Score</th>
      <th scope="col">Date</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>Python Basics</td>
      <td>90%</td>
      <td>Jan 15, 2025</td>
    </tr>
  </tbody>
</table>
```

### 1.4 Distinguishable

**Content is easy to see and hear.**

#### Color Contrast Requirements
- Normal text: **4.5:1** minimum contrast ratio
- Large text (18px+ or 14px+ bold): **3:1** minimum
- UI components: **3:1** minimum

#### Approved Color Combinations
```
✅ Pass AA:
- Gray 900 on White: 16:1
- Gray 700 on White: 8.5:1
- Blue 600 on White: 5.7:1
- Blue 700 on White: 7.5:1
- Red 600 on White: 5.9:1

❌ Fail AA:
- Gray 400 on White: 3.0:1 (use for disabled only)
- Blue 400 on White: 2.8:1
- Yellow on White: varies (use dark yellow)
```

#### Text Resizing
- [ ] Support browser zoom up to 200%
- [ ] Use relative units (rem, em, %)
- [ ] Don't disable text resizing

```css
/* ✅ Good - relative units */
body { font-size: 1rem; }
h1 { font-size: 2.25rem; }
.container { padding: 1.5rem; }

/* ❌ Bad - fixed units */
body { font-size: 16px; }
.container { padding: 24px; }
```

#### Don't Rely on Color Alone
```tsx
// ✅ Good - color + icon + text
<span className="error">
  <ErrorIcon /> Invalid email format
</span>

// ❌ Bad - color only
<span className="text-red-500">Invalid</span>
```

---

## ⚙️ Operable

### 2.1 Keyboard Accessible

**All functionality available from keyboard.**

#### Implementation Checklist
- [ ] All interactive elements focusable with Tab
- [ ] Focus order is logical
- [ ] No keyboard traps
- [ ] Custom components support keyboard interaction

```tsx
// ✅ Good - keyboard accessible custom button
<button
  onClick={handleClick}
  onKeyDown={(e) => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      handleClick();
    }
  }}
>
  Submit Quiz
</button>

// ✅ Good - skip link
<a href="#main-content" className="skip-link">
  Skip to main content
</a>
```

#### Focus Management
- [ ] Visible focus indicators (don't remove outline without replacement)
- [ ] Focus moves to modal when opened
- [ ] Focus returns to trigger when modal closes
- [ ] Focus within error field on form submit error

```css
/* ✅ Good focus indicator */
button:focus {
  outline: 2px solid #3B82F6;
  outline-offset: 2px;
}

/* ❌ Bad - removes focus */
button:focus {
  outline: none;
}
```

### 2.2 Enough Time

**Users have enough time to read and use content.**

#### Implementation
- [ ] No time limits on quiz questions (or allow extension)
- [ ] Warning before session timeout
- [ ] Option to extend time
- [ ] Pause/stop for moving content

### 2.3 Seizures and Physical Reactions

**Do not design content that causes seizures.**

#### Implementation
- [ ] No flashing content (more than 3 times/second)
- [ ] Respect `prefers-reduced-motion`

```css
@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }
}
```

### 2.4 Navigable

**Ways to help users navigate and find content.**

#### Implementation Checklist
- [ ] Page titles describe content
- [ ] Focus order preserves meaning
- [ ] Link purposes clear from text
- [ ] Multiple ways to find pages (search, nav, sitemap)
- [ ] Headings and labels describe topic

```tsx
// ✅ Good page structure
<head>
  <title>Python Basics Quiz - Quiz Agent</title>
</head>

// ✅ Good link text
<a href="/quizzes/123">Take Python Basics Quiz</a>

// ❌ Bad link text
<a href="/quizzes/123">Click here</a>
```

#### Breadcrumbs
```tsx
<nav aria-label="Breadcrumb">
  <ol>
    <li><a href="/">Home</a></li>
    <li><a href="/quizzes">Quizzes</a></li>
    <li aria-current="page">Python Basics</li>
  </ol>
</nav>
```

### 2.5 Input Modalities

**Make it easier to operate through various inputs.**

#### Implementation
- [ ] Touch targets minimum 44x44px
- [ ] Support touch and pointer gestures
- [ ] No gesture-only interactions
- [ ] Pointer cancellation (can undo before completing)

```css
/* ✅ Good touch target */
.button {
  min-width: 44px;
  min-height: 44px;
  padding: 0.75rem 1.5rem;
}
```

---

## 🧠 Understandable

### 3.1 Readable

**Text is readable and understandable.**

#### Implementation
- [ ] Page language declared (`<html lang="en">`)
- [ ] Language changes marked (`<span lang="es">`)
- [ ] Use simple, clear language
- [ ] Define unusual words or jargon

### 3.2 Predictable

**Pages appear and operate in predictable ways.**

#### Implementation Checklist
- [ ] Consistent navigation across pages
- [ ] Consistent component behavior
- [ ] No unexpected context changes on input
- [ ] Changes initiated by user

```tsx
// ✅ Good - no surprise on focus
<input
  type="text"
  onFocus={() => setShowHint(true)}  // Visual change only
  onChange={handleChange}
/>

// ❌ Bad - form submits on blur
<input onBlur={() => submitForm()} />  // Unexpected!
```

### 3.3 Input Assistance

**Help users avoid and correct mistakes.**

#### Implementation Checklist
- [ ] Identify input errors clearly
- [ ] Provide error suggestions
- [ ] Confirm important submissions
- [ ] Allow error correction

```tsx
// ✅ Good error handling
<div>
  <label htmlFor="email">Email</label>
  <input
    id="email"
    type="email"
    aria-invalid={errors.email ? "true" : "false"}
    aria-describedby="email-error"
  />
  {errors.email && (
    <span id="email-error" role="alert" className="error-message">
      Please enter a valid email (e.g., user@example.com)
    </span>
  )}
</div>

// ✅ Good confirmation for important actions
<Dialog>
  <DialogTrigger>Delete Quiz</DialogTrigger>
  <DialogContent>
    <DialogTitle>Delete this quiz?</DialogTitle>
    <p>This action cannot be undone.</p>
    <Button variant="destructive">Delete</Button>
    <Button variant="outline">Cancel</Button>
  </DialogContent>
</Dialog>
```

---

## ♿ Robust

### 4.1 Compatible

**Maximize compatibility with assistive technologies.**

#### Implementation Checklist
- [ ] Valid HTML with proper nesting
- [ ] ARIA roles used correctly
- [ ] Status messages announced to screen readers
- [ ] Test with screen readers (NVDA, VoiceOver, JAWS)

```tsx
// ✅ Good ARIA usage
<div role="tablist" aria-label="Quiz categories">
  <button
    role="tab"
    aria-selected={activeTab === 'all'}
    aria-controls="panel-all"
    id="tab-all"
  >
    All Quizzes
  </button>
  <div
    role="tabpanel"
    id="panel-all"
    aria-labelledby="tab-all"
  >
    {/* Content */}
  </div>
</div>

// ✅ Good live regions for dynamic content
<div aria-live="polite" aria-atomic="true">
  {isLoading && 'Loading quiz...'}
  {isSuccess && 'Quiz submitted successfully!'}
  {error && `Error: ${error}`}
</div>
```

---

## 🧪 Testing Checklist

### Manual Testing
- [ ] Navigate entire site with keyboard only
- [ ] Test with screen reader (NVDA/VoiceOver)
- [ ] Zoom to 200% and verify layout
- [ ] Check color contrast with tool
- [ ] Disable CSS and verify content order
- [ ] Test with high contrast mode

### Automated Testing
- [ ] Run axe-core or Lighthouse accessibility audit
- [ ] Use WAVE browser extension
- [ ] Include accessibility in CI/CD pipeline

### User Testing
- [ ] Test with users who use assistive technology
- [ ] Gather feedback on navigation clarity
- [ ] Test form completion flow

---

## 🛠️ Tools & Resources

### Testing Tools
- **axe DevTools** - Browser extension
- **WAVE** - Web accessibility evaluation tool
- **Lighthouse** - Built into Chrome DevTools
- **Color Contrast Analyzer** - Check contrast ratios
- **NVDA** - Free screen reader for Windows
- **VoiceOver** - Built-in screen reader for macOS

### Resources
- [WCAG 2.1 Guidelines](https://www.w3.org/WAI/WCAG21/quickref/)
- [WebAIM](https://webaim.org/)
- [A11y Project](https://www.a11yproject.com/)
- [Inclusive Components](https://inclusive-components.design/)

---

## 📊 Accessibility Statement

Quiz Agent is committed to ensuring digital accessibility for people with disabilities. We continually improve the user experience and apply relevant accessibility standards.

**Conformance Level:** WCAG 2.1 Level AA

**Last Updated:** February 2025

**Contact:** For accessibility concerns, contact support@quizagent.com
