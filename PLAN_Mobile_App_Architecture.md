# Mobile App Plan

## Overview
Plan for mobile integration with mungbean thresher project.

## Registry System Integration Plan

### Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    MOBILE APP (Offline-First)                 │
│  • Collects registration data offline                          │
│  • Stores locally (JSON/ SQLite)                             │
│  • Syncs to web backend when online (POST /api/registrations)  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    WEB BACKEND (New Layer)                     │
│  • Flask/FastAPI app                                         │
│  • SQLite / Supabase backend (handles < 1,000 records)        │
│  • Auth: email/password or phone OTP                         │
│  • API endpoints for:                                        │
│    - POST /api/registrations (mobile app sync)               │
│    - GET /api/registrations?owner=x (owner view)             │
│    - GET /api/registrations?search=x (GAIA staff view)       │
│    - POST /api/registrations (new registration)              │
│    - PUT /api/registrations/:id (owner update)               │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    GAIA WEBSITE (Static HTML + New API)       │
│  • Current: static HTML + Zoho CRM forms                      │
│  • New: Fetches data via API, renders owner dashboard          │
│  • Public page: list of machines (anonymized, GAIA-staff filtered)│
│  • Private page: owner login → view their machine(s)          │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    THRESER CAD REPO (Registry Data Source)    │
│  • docs/registrations.jsonl — JSONL file (source of truth)     │
│  • Exported via API from web backend                           │
│  • Not directly accessed by website (go through backend)       │
└─────────────────────────────────────────────────────────────────┘
```

### Detailed Implementation Plan

### 1. **Backend Service (New Layer)**

**Tech:** Python Flask or FastAPI (lightweight, easy to deploy)

**Database:** SQLite for simplicity (handles < 1,000 records easily) or Supabase/Firebase (free tier)

**Endpoints needed:**

| Endpoint | Method | Description | Auth |
|---|---|---|---|
| `/api/registrations` | GET | List registrations (filtered by role) | None (public) / Owner (private) |
| `/api/registrations` | POST | Create new registration | Public (from mobile app) |
| `/api/registrations/:id` | GET | Get single registration by ID | Owner / GAIA staff |
| `/api/registrations/:id` | PUT/PATCH | Update registration | Owner |
| `/api/auth/login` | POST | Login/token generation | Credentials |
| `/api/auth/me` | GET | Current user info | Token |

**Data model — two-phase registration**

The registration data has **two distinct phases**, each with its own form and record:

#### Phase 1: Testing / Pre-Commissioning (Input Estimates)
*Captured when machine is first deployed for field testing*

```json
{
  "build_profile": "standard",
  "serial_number": "THR-2026-001",
  "purchase_date": "2026-06-15",
  "operator_name": "Juan dela Cruz",
  "requested_by": "Ramon Mercado",
  "farm_location": "Brgy. Sto. Nino, Nueva Ecija",
  "ha_planted": 2.5,          // hectares planted (estimate)
  "pods_requested": 500,      // estimated pods to thresh
  "output_weight_kg": 425,    // expected cleaned output (estimate)
  "payment_type": "cash",     // or "percentage"
  "testing_notes": "Initial field test parameters"
}
```
*Form: `testing-registration.html` — filled during initial deployment*

#### Phase 2: Commissioned / Official Launch (Actual Operation Data)
*Captured after commissioning phase, replaces Phase 1 estimates with real measurements*

```json
{
  "build_profile": "standard",
  "serial_number": "THR-2026-001",
  "purchase_date": "2026-06-15",
  "operator_name": "Juan dela Cruz",
  "requested_by": "Ramon Mercado",
  "farm_location": "Brgy. Sto. Nino, Nueva Ecija",
  "output_weight_kg": 480,     // actual output (measured)
  "paid_output_kg": 24.0,      // actual paid output (if percentage payment)
  "paid_pods": 480,            // actual paid pods (if percentage payment)
  "actual_throughput_pods_per_day": 120,  // measured throughput
  "shelling_efficiency_pct": 92.5,        // measured % shelling efficiency
  "kernel_damage_pct": 3.2,               // measured % kernel damage
  "commissioning_date": "2026-09-01",     // when officially launched
  "commissioning_notes": "Post-test performance summary"
}
```
*Form: `commissioning-registration.html` — filled after testing phase concludes*

#### Data Transition Flow

```
┌─────────────────────────────────────────────────────────────┐
│  Phase 1: Testing Form                            │
│  (ha_planted, pods_requested, output_weight_kg)      │
│  ──────────────────────────────────────────────────────► │
│  Backend stores as "testing" status record             │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│  Field testing → data collected (actual throughput,        │
│   efficiency, losses, etc.)                          │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│  Phase 2: Commissioning Form                        │
│  (actual_output_weight_kg, paid_output_kg,             │
│   paid_pods, throughput, efficiency, damage)          │
│  ──────────────────────────────────────────────────────► │
│  Backend updates record: status → "commissioned"        │
└─────────────────────────────────────────────────────────────┘
```

### 2. **Website Integration (gaia-website)**

**Current state:** Static HTML with Zoho CRM forms

**Changes needed:**

A. **Add API client JavaScript** to fetch/render registry data

```html
<!-- Example: Owner dashboard section -->
<div id="owner-dashboard" style="display:none;">
  <h2>Your Machine Registration</h2>
  <form id="reg-form">
    <!-- Fields pre-populated from API -->
    <input type="hidden" name="serial_number" value="THR-2026-001">
    <div class="form-group">
      <label>Operator Name</label>
      <input type="text" name="operator_name" required>
    </div>
    <!-- ... other fields -->
    <button type="submit">Save Changes</button>
  </form>
</div>
```

B. **Protect owner routes** — simple token-based auth (no full OAuth needed initially)

C. **Add public registry page** — list all machines with filtering by build_profile, location (anonymized)

D. **Modify existing Zoho forms** to POST to `/api/registrations` instead of Zoho's endpoint (or keep Zoho for contact forms and add new API-based registry forms)

### 3. **Thresher CAD Registry Integration**

**Current state:** `docs/registrations.jsonl` — JSONL file, updated via CLI

**Changes needed:**

A. **Add API sync script** to thresher CAD repo:

```powershell
# Sync local registry to web backend
.\.venv\Scripts\python.exe -c "
import requests, json
with open('docs/registrations.jsonl') as f:
    for line in f:
        record = json.loads(line.strip())
        requests.post('https://your-website.com/api/registrations', json=record)
"
```

B. **Update CLI registration command** to also POST to web backend:

```powershell
# After successful local registration, sync to web
python thresher_cad/registration.py --profile standard --serial THR-2026-001 ... 
# Then automatically POST to https://your-website.com/api/registrations
```

C. **Keep JSONL as source of truth** — web backend reads/writes to its own DB, but can sync nightly from the JSONL file if needed.

### 4. **Mobile App Sync Flow**

**When online:**
1. Mobile app collects registration data offline
2. When online, app POSTs to `https://your-website.com/api/registrations`
3. Backend validates and stores in DB
4. Website immediately shows new registration (if owner is logged in)

**When offline:**
1. Mobile app stores data locally
2. Later, when online, app syncs pending records
3. No data loss

### 5. **Security & Privacy**

Since this is "standard business data privacy":

A. **Owner authentication:** Simple email/password or phone OTP (no need for complex SSO initially)

B. **Data isolation:** Each owner can only view/edit their own records (filtered by `operator_name` or `serial_number`)

C. **GAIA staff override:** Separate auth guard for `/api/registrations?search=x` — only staff can search/filter all records

D. **No public exposure of personal data:** Public registry page shows anonymized data only (e.g., "Standard build machine in Nueva Ecija" without names/phones)

E. **HTTPS everywhere:** Ensure backend runs over HTTPS

### 6. **Deployment Options**

**Option A: Add to existing website repo**
- Add `backend/` folder with Flask app
- Deploy to existing hosting (if it supports Python) or Vercol/Render
- Keep website HTML as-is, add API calls via JavaScript

**Option B: Separate small repo**
- `gaia-registry/` — just the backend API
- `gaia-website/` — updated to consume the API
- Easier to scale independently

**Option C: BaaS (Backend-as-a-Service)**
- Use Supabase or Firebase Auth + Database
- Fastest to implement (1-2 days)
- Free tier handles < 1,000 records
- Built-in authentication, storage, and APIs

### 7. **Recommended Immediate Steps**

1. **Week 1:** Set up backend (Flask + SQLite or Supabase)
2. **Week 2:** Migrate existing `docs/registrations.jsonl` data to backend DB
3. **Week 3:** Add API endpoints and website JavaScript to fetch owner data
4. **Week 4:** Update mobile app sync code and test end-to-end flow
5. **Week 5:** Add public registry page with GAIA staff search capability

### 8. **Sample API Flow**

```
Mobile App (offline data)
        │
        ▼
POST /api/registrations  ──────► Backend (saves to DB)
        │
        ▼
Website fetches: GET /api/registrations?owner=current_user
        │
        ▼
Renders owner dashboard with their machine details
        │
        ▼
User edits → PUT /api/registrations/:id
        │
        ▼
Backend updates record + optional sync to thresher_cad JSONL
```

### 9. **Operational Form (Per-Operation Logging)**

**Available in:**
- Mobile app (primary, offline-first)
- Web dashboard (user login, after sync)
- GAIA admin dashboard (full view of all operations)

**Fields collected per operation:**

| Field | Type | Description |
|---|---|---|
| `input_weight_kg` | number | Weight of mung bean pods before loading (kg) |
| `output_weight_kg` | number | Weight of cleaned beans after threshing (kg) |
| `payment_method` | enum | `cash` or `percentage` |
| `notes` | string | Optional: issues, observations, weather, etc. |

**Computed fields (on-the-fly, not stored):**

- `payment_percentage` — retrieved from the machine's Phase 2 registration record
- `computed_payment_php` — calculated as follows:
  - **Cash payment**: `output_weight_kg × 0.05 × 60` PHP (= 5% × ₱60/kg per default constants)
  - **Percentage payment**: `output_weight_kg × payment_percentage / 100 × 60` PHP

**Data flow:**

```
Mobile App (offline) ──► Store locally
                   │
                   ▼ (when online)
Web Backend ──► Sync with registered machine
                   │
                   ▼
GAIA Web Dashboard ──► View all operations for a machine
```

### 10. **Receipt Printing (Immediate After Operation)**

**Behavior:** Thermal receipt printer (Bluetooth) prints automatically immediately after the operation form is submitted and saved.

**Receipt content:**

```
GAIA ELITE INC.
Mungbean Thresher Operation Receipt

Machine Serial: THR-2026-001
Date: 2026-09-15
Operator: Juan dela Cruz

Input Weight: 500.0 kg
Output Weight: 425.0 kg
Efficiency: 85.0%

Payment Method: Cash = 5% x 425.0kg x 60 = ₱1275
(or) Payment: 5% of output = 21.25 kg of clean mungbeans

GAIA Contact: +63 917 968 9104
Thanks for your business!
```

**Print flow:**

```
Submit operation form
        │
        ▼
Backend saves record
        │
        ▼
Trigger Bluetooth print job
        │
        ▼
Receipt printed physically
        │
        ▼
Success feedback to user
```

**Alternative (if no printer available):**
- PDF export option in the app
- "Save to phone" option
- Email receipt (if internet available)

### 11. **Sync Behavior: Mobile App ↔ Web Dashboard (Updated)**

- **Mobile app**: Form fills out, stores locally, syncs to backend when online (both registration + operational forms)
- **Web dashboard**: Shows synced records, GAIA admin can view all machines' operation history
- **Conflict resolution**: Last-write-wins based on timestamp; version field in each record
- **Offline-first**: Mobile app works fully offline; all data syncs when connection is restored

### 12. **Recommended Immediate Steps (Updated)**

1. **Week 1:** Set up backend (Flask + SQLite or Supabase) with registration + operational form endpoints
2. **Week 2:** Implement mobile app operational form (offline-first, Bluetooth receipt print)
3. **Week 3:** Add web dashboard operational form and sync functionality
4. **Week 4:** Test end-to-end flow: mobile form → sync → web dashboard → receipt print
5. **Week 5:** Deploy and train operators on using the operational form

### 13. **Sample API Flow — Operational Form**

```
Mobile App User Submits Operation Form
        │
        ▼
POST /api/operations  (input_weight_kg, output_weight_kg, payment_method, notes)
        │
        □ Store locally (offline)
        □□ Sync to backend when online
        ▼
Backend validates & saves
        │
        ▼
Compute: computed_payment_php = output_weight_kg × (payment_percentage / 100) × 60 PHP  # Cash: 5% × ₱60/kg default; Percentage: user-specified % × ₱60/kg
        │
        ▼
Trigger: Bluetooth print receipt job
        │
        ▼
Receipt printed physically
        │
        ▼
Response: {"status": "success", "receipt_printed": true}
        │
        ▼
Mobile app shows: "Receipt printed successfully"
```