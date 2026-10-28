# Design System Documentation

Echo Chamber's visual design system featuring glassmorphism, animated gradients, and modern UI patterns.

## Table of Contents
- [Design Philosophy](#design-philosophy)
- [Color System](#color-system)
- [Typography](#typography)
- [Components](#components)
- [Animations](#animations)
- [Responsive Design](#responsive-design)
- [Customization](#customization)

## Design Philosophy

### Core Principles

**1. Unique & Memorable**
- Not another generic chat interface
- Distinctive glassmorphism aesthetic
- Animated gradient backgrounds
- Smooth, polished interactions

**2. Functional Beauty**
- Visual hierarchy guides user actions
- Color conveys personality and state
- Animations provide feedback
- Glass effects add depth without distraction

**3. Modern & Professional**
- Clean, minimal interface
- Sophisticated color palette
- Subtle but noticeable animations
- Production-ready polish

### Visual Language

- **Glassmorphism:** Translucent panels with blur effects
- **Gradients:** Vibrant, animated color combinations
- **Depth:** Layered UI with shadows and blur
- **Motion:** Smooth transitions and hover effects
- **Color:** Purple/blue base with personality-specific accents

## Color System

### Base Colors

```css
/* Background */
--bg-dark: #0a0a0f;           /* Deep navy, main background */
--bg-gradient-start: #1a1a2e; /* Gradient start */
--bg-gradient-end: #0a0a0f;   /* Gradient end */

/* Glass Effects */
--glass-bg: rgba(255, 255, 255, 0.05);  /* Base glass */
--glass-border: rgba(255, 255, 255, 0.1); /* Glass borders */
--glass-hover: rgba(255, 255, 255, 0.08); /* Hover state */

/* Primary Colors */
--primary: #8b5cf6;           /* Purple */
--primary-light: #a78bfa;     /* Light purple */
--primary-dark: #7c3aed;      /* Dark purple */

/* Accent Colors */
--accent-blue: #3b82f6;       /* Blue accent */
--accent-cyan: #06b6d4;       /* Cyan accent */
--accent-pink: #ec4899;       /* Pink accent */
```

### Gradient System

**Primary Gradient:**
```css
background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
```

**Animated Orbs:**
- **Purple Orb:** `#9333ea` → `#7c3aed` (top-left)
- **Blue Orb:** `#3b82f6` → `#2563eb` (bottom-right)
- **Pink Orb:** `#ec4899` → `#db2777` (center, optional)

### Personality Colors

Each AI personality has a distinct color:

```css
/* Philosopher */
--philosopher-primary: #8b5cf6;
--philosopher-secondary: #a78bfa;
--philosopher-gradient: linear-gradient(135deg, #667eea 0%, #764ba2 100%);

/* Devil's Advocate */
--advocate-primary: #ef4444;
--advocate-secondary: #f87171;
--advocate-gradient: linear-gradient(135deg, #f97316 0%, #ef4444 100%);

/* Optimist */
--optimist-primary: #10b981;
--optimist-secondary: #34d399;
--optimist-gradient: linear-gradient(135deg, #10b981 0%, #059669 100%);

/* Realist */
--realist-primary: #3b82f6;
--realist-secondary: #60a5fa;
--realist-gradient: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);

/* Creative */
--creative-primary: #ec4899;
--creative-secondary: #f472b6;
--creative-gradient: linear-gradient(135deg, #ec4899 0%, #d946ef 100%);
```

### Text Colors

```css
--text-primary: rgba(255, 255, 255, 0.95);   /* Main text */
--text-secondary: rgba(255, 255, 255, 0.7);  /* Secondary text */
--text-muted: rgba(255, 255, 255, 0.5);      /* Muted text */
--text-disabled: rgba(255, 255, 255, 0.3);   /* Disabled state */
```

## Typography

### Font Family

```css
font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 
             'Oxygen', 'Ubuntu', 'Cantarell', 'Fira Sans', 'Droid Sans',
             'Helvetica Neue', sans-serif;
```

System fonts provide:
- Native look and feel
- Fast rendering
- Cross-platform consistency

### Font Scales

```css
/* Headers */
h1 { font-size: 2.5rem; font-weight: 700; }  /* 40px */
h2 { font-size: 2rem; font-weight: 600; }    /* 32px */
h3 { font-size: 1.5rem; font-weight: 600; }  /* 24px */

/* Body */
body { font-size: 1rem; }                     /* 16px */
small { font-size: 0.875rem; }                /* 14px */
.caption { font-size: 0.75rem; }              /* 12px */
```

### Font Weights

- **700 (Bold):** Titles, important actions
- **600 (Semi-bold):** Headers, labels
- **500 (Medium):** Buttons, tabs
- **400 (Normal):** Body text, descriptions

## Components

### Glass Panel

The fundamental building block of the UI.

```css
.glass-panel {
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 20px;
  box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
}
```

**Variations:**
- **Hover:** Increase background opacity to 0.08
- **Active:** Add inner shadow
- **Disabled:** Reduce opacity to 0.5

### Buttons

**Primary Button:**
```css
.button-primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 12px 32px;
  border-radius: 12px;
  font-weight: 500;
  transition: all 0.3s ease;
}

.button-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 25px rgba(102, 126, 234, 0.4);
}
```

**Glass Button:**
```css
.button-glass {
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  color: rgba(255, 255, 255, 0.9);
  padding: 12px 32px;
  border-radius: 12px;
}

.button-glass:hover {
  background: rgba(255, 255, 255, 0.08);
}
```

### Input Fields

```css
.input-field {
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
  padding: 16px 20px;
  color: white;
  transition: all 0.3s ease;
}

.input-field:focus {
  background: rgba(255, 255, 255, 0.08);
  border-color: rgba(139, 92, 246, 0.5);
  outline: none;
  box-shadow: 0 0 0 3px rgba(139, 92, 246, 0.1);
}
```

### Message Bubbles

**User Message:**
```css
.message-user {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 14px 20px;
  border-radius: 20px 20px 4px 20px;
  max-width: 70%;
  margin-left: auto;
}
```

**AI Message:**
```css
.message-ai {
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  color: rgba(255, 255, 255, 0.95);
  padding: 14px 20px;
  border-radius: 20px 20px 20px 4px;
  max-width: 70%;
}
```

### Personality Cards

```css
.personality-card {
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(10px);
  border: 2px solid rgba(255, 255, 255, 0.1);
  border-radius: 20px;
  padding: 24px;
  transition: all 0.3s ease;
  cursor: pointer;
}

.personality-card:hover {
  transform: translateY(-8px);
  background: rgba(255, 255, 255, 0.08);
  border-color: rgba(139, 92, 246, 0.5);
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.3);
}

.personality-card.selected {
  background: linear-gradient(135deg, 
    rgba(102, 126, 234, 0.2) 0%, 
    rgba(118, 75, 162, 0.2) 100%);
  border-color: #8b5cf6;
  box-shadow: 0 0 30px rgba(139, 92, 246, 0.3);
}
```

## Animations

### Gradient Orbs

Ambient background animation:

```css
.gradient-orb {
  position: absolute;
  border-radius: 50%;
  filter: blur(100px);
  opacity: 0.6;
  animation: float 20s ease-in-out infinite;
}

@keyframes float {
  0%, 100% { transform: translate(0, 0) scale(1); }
  33% { transform: translate(30px, -50px) scale(1.1); }
  66% { transform: translate(-20px, 20px) scale(0.9); }
}
```

**Orb Positions:**
- **Purple:** `top: 10%; left: 10%; width: 400px; height: 400px;`
- **Blue:** `bottom: 10%; right: 10%; width: 500px; height: 500px;`

### Hover Transitions

```css
/* Standard hover lift */
.hover-lift {
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.hover-lift:hover {
  transform: translateY(-2px);
}

/* Glow effect */
.hover-glow:hover {
  box-shadow: 0 0 30px rgba(139, 92, 246, 0.4);
}
```

### Loading States

**Pulse Animation:**
```css
@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.loading {
  animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
}
```

**Spinner:**
```css
@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.spinner {
  border: 3px solid rgba(255, 255, 255, 0.1);
  border-top-color: #8b5cf6;
  border-radius: 50%;
  width: 24px;
  height: 24px;
  animation: spin 1s linear infinite;
}
```

### Fade Transitions

```css
.fade-enter {
  opacity: 0;
  transform: translateY(10px);
}

.fade-enter-active {
  opacity: 1;
  transform: translateY(0);
  transition: all 0.3s ease-out;
}

.fade-exit {
  opacity: 1;
}

.fade-exit-active {
  opacity: 0;
  transform: translateY(-10px);
  transition: all 0.2s ease-in;
}
```

## Responsive Design

### Breakpoints

```css
/* Mobile First */
:root {
  --container-padding: 20px;
  --grid-columns: 1;
}

/* Tablet: 768px+ */
@media (min-width: 768px) {
  :root {
    --container-padding: 40px;
    --grid-columns: 2;
  }
}

/* Desktop: 1024px+ */
@media (min-width: 1024px) {
  :root {
    --container-padding: 60px;
    --grid-columns: 3;
  }
}

/* Large Desktop: 1440px+ */
@media (min-width: 1440px) {
  :root {
    --container-padding: 80px;
    --grid-columns: 4;
  }
}
```

### Mobile Adaptations

**Chat Interface:**
```css
/* Mobile: Full screen chat */
@media (max-width: 768px) {
  .chat-container {
    height: 100vh;
    border-radius: 0;
  }
  
  .message {
    max-width: 85%; /* Wider on mobile */
  }
}
```

**Personality Selector:**
```css
/* Mobile: Stack cards */
@media (max-width: 768px) {
  .personality-grid {
    grid-template-columns: 1fr;
    gap: 16px;
  }
}
```

## Customization

### Changing Primary Color

Replace purple with your brand color:

```css
/* In index.css or App.css */
:root {
  --primary: #your-color;
  --primary-light: #your-light-color;
  --primary-dark: #your-dark-color;
}

/* Update gradients */
.gradient-primary {
  background: linear-gradient(135deg, 
    var(--primary-light) 0%, 
    var(--primary-dark) 100%);
}
```

### Adjusting Glass Effect

**More Opaque:**
```css
.glass-panel {
  background: rgba(255, 255, 255, 0.1); /* Increase from 0.05 */
  backdrop-filter: blur(15px); /* Increase blur */
}
```

**Less Opaque:**
```css
.glass-panel {
  background: rgba(255, 255, 255, 0.03); /* Decrease from 0.05 */
  backdrop-filter: blur(5px); /* Decrease blur */
}
```

### Changing Animation Speed

```css
/* Slower animations */
.gradient-orb {
  animation-duration: 30s; /* From 20s */
}

/* Faster hover transitions */
.hover-lift {
  transition-duration: 0.2s; /* From 0.3s */
}
```

### Dark/Light Mode

Currently dark mode only. To add light mode:

```css
/* Light mode variables */
[data-theme="light"] {
  --bg-dark: #ffffff;
  --glass-bg: rgba(0, 0, 0, 0.05);
  --glass-border: rgba(0, 0, 0, 0.1);
  --text-primary: rgba(0, 0, 0, 0.95);
  --text-secondary: rgba(0, 0, 0, 0.7);
}
```

### Browser-Specific Adjustments

**Safari:**
```css
/* Better blur support */
@supports (-webkit-backdrop-filter: none) {
  .glass-panel {
    -webkit-backdrop-filter: blur(10px);
  }
}
```

**Firefox:**
```css
/* Firefox doesn't support backdrop-filter yet */
@-moz-document url-prefix() {
  .glass-panel {
    background: rgba(255, 255, 255, 0.1); /* More opaque fallback */
  }
}
```

## Accessibility

### Color Contrast

All text meets WCAG AA standards:
- Primary text: 15:1 contrast ratio
- Secondary text: 7:1 contrast ratio
- Muted text: 4.5:1 contrast ratio

### Focus States

```css
.focusable:focus {
  outline: 2px solid var(--primary);
  outline-offset: 2px;
}

/* For glass elements */
.glass-panel:focus-within {
  border-color: var(--primary);
  box-shadow: 0 0 0 3px rgba(139, 92, 246, 0.2);
}
```

### Reduced Motion

```css
@media (prefers-reduced-motion: reduce) {
  * {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }
  
  .gradient-orb {
    animation: none;
  }
}
```

## Performance Tips

**Optimize Blur:**
```css
/* Use will-change for animated blur elements */
.glass-panel {
  will-change: backdrop-filter;
}

/* Remove when not needed */
.glass-panel.static {
  will-change: auto;
}
```

**GPU Acceleration:**
```css
.animated-element {
  transform: translateZ(0); /* Force GPU */
}
```

**Reduce Paint:**
```css
/* Contain layout changes */
.chat-message {
  contain: layout style paint;
}
```

---

This design system creates Echo Chamber's distinctive look while maintaining usability and performance. Customize variables to match your brand while keeping the core glassmorphism aesthetic.
