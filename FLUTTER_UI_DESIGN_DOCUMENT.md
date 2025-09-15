# KarigorAI Flutter App - UI Design Document

## Design System & Color Palette

### Primary Colors (from web app analysis)
- **Techno Navy**: `#22345C` - Primary brand color
- **Karigor Gold**: `#E6A426` - Accent and CTA color  
- **Glass Background**: `rgba(255,255,255,0.6)` - 60% white opacity
- **Glass Border**: `rgba(255,255,255,0.3)` - 30% white opacity

### Typography (Inter Font Family)
- **Heading XL**: 48px, Black (900), Techno Navy
- **Heading Large**: 32px, Black (900), Techno Navy  
- **Heading Medium**: 24px, Bold (700), Techno Navy
- **Body Large**: 18px, Medium (500), Techno Navy 80%
- **Body Medium**: 16px, Regular (400), Techno Navy 70%
- **Body Small**: 14px, Regular (400), Techno Navy 60%

### Glass Morphism Effect
All cards and containers use glassmorphism with:
- Background: `rgba(255,255,255,0.6)`
- Border: `rgba(255,255,255,0.3)`
- Backdrop blur: 12px
- Shadow: `rgba(34,52,92,0.12)` with 32px blur

## Key Screen Layouts

### 1. Welcome/Onboarding Screen
```
┌─────────────────────────────────┐
│            KarigorAI            │
│        (Animated Logo)          │
├─────────────────────────────────┤
│    Hero Illustration/Animation  │
│    "AI-Powered Storytelling"    │
│                                 │
│ • Create Amazing Stories        │
│ • AI Character Voices           │
│ • Generate Instantly            │
├─────────────────────────────────┤
│     [Get Started - Gold]        │
│  Already have account? Sign In  │
└─────────────────────────────────┘
```

### 2. Authentication Screens

#### Login
```
┌─────────────────────────────────┐
│  ← Back      KarigorAI          │
├─────────────────────────────────┤
│       Welcome Back!             │
│   Sign in to your account       │
│                                 │
│ Email: [________________]       │
│ Password: [_____________] 👁    │
│                                 │
│ [ ] Remember me  Forgot Pwd?    │
│                                 │
│     [Sign In - Gold]            │
│                                 │
│ ────────── OR ──────────        │
│ [Continue with Google]          │
│                                 │
│ Don't have account? Sign Up     │
└─────────────────────────────────┘
```

### 3. Dashboard/Home Screen  
```
┌─────────────────────────────────┐
│ ☰  KarigorAI        👤 🔔      │
├─────────────────────────────────┤
│   Welcome back, [Name]!         │
│   Ready to create today?        │
│                                 │
│ Quick Actions (Glass Cards):    │
│ ┌─────────┬─────────┬─────────┐ │
│ │ ✍️ Generate│ 👥 Chars│ 📸 Caption│ │
│ │ Stories │ Manage  │ Generate│ │
│ └─────────┴─────────┴─────────┘ │
│                                 │
│ Recent Stories:                 │
│ ┌─────────────────────────────┐ │
│ │ "A brave cat..." - Himu     │ │
│ │ 2 hours ago             💖   │ │
│ └─────────────────────────────┘ │
│                                 │
│ Analytics: 150 Stories Created  │
└─────────────────────────────────┘
```

### 4. Story Generation Screen
```
┌─────────────────────────────────┐
│ ← Generate Story        ⚙️      │
├─────────────────────────────────┤
│                                 │
│ Select Character:               │
│ ┌─────────────────────────────┐ │
│ │ [👤] Himu ▼                 │ │
│ │ Professional storyteller    │ │
│ └─────────────────────────────┘ │
│                                 │
│ Story Prompt:                   │
│ ┌─────────────────────────────┐ │
│ │ What story would you like   │ │
│ │ to create today?            │ │
│ │                             │ │
│ │ E.g., "A brave cat who..."  │ │
│ └─────────────────────────────┘ │
│                                 │
│    [Generate Story - Gold]      │
│                                 │
│ Generated Story (Expandable):   │
│ ┌─────────────────────────────┐ │
│ │ [Story content or loading]  │ │
│ │ [💖] [📋] [🔄] [📤]        │ │
│ └─────────────────────────────┘ │
└─────────────────────────────────┘
```

### 5. Characters Screen
```
┌─────────────────────────────────┐
│ ← Characters            [+]     │
├─────────────────────────────────┤
│ 🔍 Search characters...         │
│                                 │
│ ┌─────────────────────────────┐ │
│ │ [👤] Himu               ⋮   │ │
│ │ Professional storyteller    │ │
│ │ Created: 2 days ago         │ │
│ │ Used: 45 times             │ │
│ └─────────────────────────────┘ │
│                                 │
│ ┌─────────────────────────────┐ │
│ │ [👤] Harry Potter       ⋮   │ │
│ │ Young wizard character      │ │
│ │ Created: 1 week ago         │ │
│ │ Used: 12 times             │ │
│ └─────────────────────────────┘ │
│                                 │
│ Character Limit: 3/5            │
└─────────────────────────────────┘
```

### 6. History/Library Screen
```
┌─────────────────────────────────┐
│ ← History              🔍 ⋮     │
├─────────────────────────────────┤
│ [All] [Favorites] [Recent]      │
│                                 │
│ 🔍 Search stories...            │
│                                 │
│ ┌─────────────────────────────┐ │
│ │ 📖 A brave cat story... 💖  │ │
│ │ Generated with Himu         │ │
│ │ 2 hours ago                 │ │
│ │ Once upon a time in a...    │ │
│ │ [Expand] [Share] [Edit]     │ │
│ └─────────────────────────────┘ │
│                                 │
│ ┌─────────────────────────────┐ │
│ │ 📖 Adventure in the city... │ │
│ │ Generated with Harry Potter │ │
│ │ Yesterday                   │ │
│ │ The young wizard found...   │ │
│ │ [Expand] [Share] [Edit]     │ │
│ └─────────────────────────────┘ │
└─────────────────────────────────┘
```

## Navigation Structure

### Bottom Navigation (Primary)
- **Home** (Dashboard) - House icon
- **Generate** (Story/Caption) - Edit icon
- **Characters** - People icon  
- **History** - History icon
- **Profile** - Person icon

### Drawer Menu (Secondary)
- User Profile Header
- Dashboard
- Generate Story
- Generate Caption
- Characters  
- History
- Analytics
- Settings
- Help & Support
- Sign Out

## Component Specifications

### KButton Component
- **Primary**: Gold background, white text
- **Secondary**: Glass background, techno text  
- **Outline**: Transparent background, gold border
- **Sizes**: Small (32h), Medium (40h), Large (48h)
- **States**: Normal, Loading, Disabled
- **Corner Radius**: 8px

### KCard Component  
- **Glass Effect**: 60% white background, 30% white border
- **Backdrop Blur**: 12px
- **Shadow**: Techno navy 12% opacity, 32px blur
- **Corner Radius**: 12px
- **Padding**: 16px default

### KTextField Component
- **Background**: 80% white opacity
- **Border**: Glass border (unfocused), Gold (focused)  
- **Corner Radius**: 12px
- **Padding**: 16px horizontal, 16px vertical
- **Font**: Body Medium style

### StoryCard Component
- **Layout**: Title, character tag, preview text, metadata
- **Actions**: Favorite, share, delete icons
- **Expandable**: Tap to show full content
- **Character Tag**: Gold color with person icon

## User Flows

### First-Time User Flow
```
App Launch → Welcome Screen → Choose Sign Up → 
Enter Details → Email Verification → Dashboard → 
Tutorial Overlay → Select Character → Generate First Story
```

### Story Generation Flow  
```
Dashboard → Generate Tab → Select Character → 
Enter Prompt → Generate → View Result → 
[Optional: Generate Image] → Save/Favorite → Share
```

### Character Management Flow
```
Characters Tab → View List → [+ Create New] → 
Configure Character Details → Save → Test Generation
```

## Responsive Design Guidelines

### Mobile (< 600px)
- Single column layouts
- 16px screen padding
- Bottom navigation visible
- Cards full width with 16px margins

### Tablet (600px - 900px)  
- Two column layouts where appropriate
- 24px screen padding
- Bottom navigation or side drawer
- Cards with 24px margins

### Desktop (> 900px)
- Three column layouts
- 32px screen padding  
- Side navigation drawer
- Cards with 32px margins

## Animation Guidelines

### Page Transitions
- Slide from right for forward navigation
- Slide from left for back navigation
- 300ms duration with ease-in-out curve

### Loading States
- Shimmer effect for content loading
- Pulse animation for buttons
- Circular progress for API calls

### Micro-interactions
- 150ms scale down on button press
- 200ms color transition on state changes  
- Elastic bounce for successful actions

## Implementation Notes

### State Management: Riverpod
- AuthProvider for authentication state
- StoryProvider for story generation
- CharacterProvider for character management
- HistoryProvider for story history

### API Integration: Dio
- Base URL configuration
- Token interceptor for authentication
- Error handling interceptor
- Request/response logging

### Local Storage: Hive
- User preferences
- Offline story cache
- Authentication tokens (secure storage)
- Character configurations

### Platform-Specific Features
- **iOS**: Haptic feedback, native sharing
- **Android**: Material design elements, system navigation
- **Both**: Biometric authentication, push notifications

This design document ensures the Flutter app maintains visual consistency with the web application while providing optimized mobile user experience patterns. 