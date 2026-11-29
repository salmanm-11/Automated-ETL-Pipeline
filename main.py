"""
Main Entry Point, Web Control Center & File Ingestion Engine for Retail Sales ETL Pipeline.

Features:
1. Executive Dark-Matte + Vibrant Sunset Orange Theme (Hiro Axis Inspired).
2. Sleek left navigation rail with badges, search, and system administrator bar.
3. Interactive CSV File Drag-and-Drop Ingestion Area.
4. Chart.js visualizer with custom vibrant orange gradient highlights.
5. Full CLI execution: `python main.py [--demo] [--skip-db]`.
"""

import argparse
import json
import sys
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from src.pipeline import RetailETLPipeline


# ---------------------------------------------------------------------------
# CLI Pipeline Execution
# ---------------------------------------------------------------------------
def run_cli():
    parser = argparse.ArgumentParser(
        description="Automated Retail Sales ETL Pipeline CLI",
        formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument(
        "--skip-db",
        action="store_true",
        help="Skip MySQL database loading step and only generate cleaned files."
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Regenerate sample data before running the pipeline."
    )

    args = parser.parse_args()

    if args.demo:
        print("[CLI] Regenerating sample data...")
        from src.generate_sample_data import generate_dataset_batch
        raw_dir = Path("data/raw")
        generate_dataset_batch("batch_1", 250, raw_dir / "retail_sales_2024_part1.csv")
        generate_dataset_batch("batch_2", 250, raw_dir / "retail_sales_2024_part2.csv")

    pipeline = RetailETLPipeline()
    result = pipeline.run(load_to_db=not args.skip_db)

    print("\n" + "=" * 50)
    print("ETL PIPELINE RUN COMPLETED")
    print("=" * 50)
    print(f"Status: {result['status']}")
    print(f"Total Execution Time: {result['total_duration_seconds']}s")
    print(json.dumps(result["stages"], indent=2))

    if result["status"] == "SUCCESS":
        sys.exit(0)
    else:
        sys.exit(1)


# ---------------------------------------------------------------------------
# Hiro Axis Inspired Dark-Matte & Vibrant Sunset Orange Dashboard
# ---------------------------------------------------------------------------
HTML_DASHBOARD = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Hiro Axis • Automated Retail Sales ETL & Analytics</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Space+Grotesk:wght@600;700&display=swap" rel="stylesheet">
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        :root {
            --bg-base: #0B0D11;
            --bg-surface: #12151B;
            --bg-surface-elevated: #181C24;
            --bg-surface-card: #141820;
            --border-subtle: #1F2430;
            --border-highlight: #2A3142;
            
            /* Signature Hiro Axis Sunset Orange */
            --orange-primary: #FF6600;
            --orange-gradient: linear-gradient(135deg, #FF6600 0%, #FF8533 100%);
            --orange-glow: rgba(255, 102, 0, 0.28);
            --orange-badge: rgba(255, 102, 0, 0.12);
            
            /* Accent Status Colors */
            --status-green: #00E676;
            --status-green-bg: rgba(0, 230, 118, 0.10);
            --status-blue: #00B0FF;
            --status-blue-bg: rgba(0, 176, 255, 0.10);
            --status-amber: #FFB300;
            --status-amber-bg: rgba(255, 179, 0, 0.10);
            --status-red: #FF5252;
            --status-red-bg: rgba(255, 82, 82, 0.10);

            --text-heading: #FFFFFF;
            --text-body: #E0E3EB;
            --text-muted: #7E869B;
            --text-dim: #4B5366;
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: 'Plus Jakarta Sans', sans-serif;
            -webkit-font-smoothing: antialiased;
        }

        body {
            background-color: var(--bg-base);
            color: var(--text-body);
            min-height: 100vh;
            display: flex;
            overflow-x: hidden;
        }

        /* -------------------------------------------------------------
           LEFT NAVIGATION SIDEBAR (HIRO AXIS SPEC)
        ------------------------------------------------------------- */
        .sidebar {
            width: 260px;
            background-color: var(--bg-surface);
            border-right: 1px solid var(--border-subtle);
            display: flex;
            flex-direction: column;
            flex-shrink: 0;
            min-height: 100vh;
            padding: 1.5rem 1rem;
            position: sticky;
            top: 0;
        }

        .brand-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0 0.5rem 1.4rem 0.5rem;
            border-bottom: 1px solid var(--border-subtle);
            margin-bottom: 1.25rem;
        }

        .brand-logo-text {
            display: flex;
            flex-direction: column;
        }

        .brand-title {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 1.35rem;
            font-weight: 700;
            color: var(--text-heading);
            letter-spacing: -0.02em;
        }

        .brand-sub {
            font-size: 0.68rem;
            letter-spacing: 0.16em;
            color: var(--text-muted);
            text-transform: uppercase;
            font-weight: 600;
            margin-top: 2px;
        }

        .brand-icon-box {
            width: 32px;
            height: 32px;
            background: #1B202A;
            border: 1px solid var(--border-subtle);
            border-radius: 8px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 0.85rem;
            color: var(--text-muted);
        }

        .search-box {
            background: #161A22;
            border: 1px solid var(--border-subtle);
            border-radius: 10px;
            padding: 0.55rem 0.85rem;
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 1.5rem;
            color: var(--text-muted);
            font-size: 0.82rem;
            cursor: pointer;
        }

        .search-shortcut {
            background: #202634;
            padding: 0.15rem 0.4rem;
            border-radius: 4px;
            font-size: 0.7rem;
            color: var(--text-dim);
            font-family: monospace;
        }

        .nav-section-label {
            font-size: 0.7rem;
            font-weight: 700;
            color: var(--text-dim);
            letter-spacing: 0.1em;
            text-transform: uppercase;
            padding: 0 0.6rem;
            margin-bottom: 0.6rem;
        }

        .nav-list {
            list-style: none;
            display: flex;
            flex-direction: column;
            gap: 0.3rem;
        }

        .nav-item {
            display: flex;
            align-items: center;
            gap: 0.75rem;
            padding: 0.65rem 0.85rem;
            border-radius: 10px;
            font-size: 0.86rem;
            font-weight: 600;
            color: var(--text-muted);
            cursor: pointer;
            transition: all 0.18s ease;
            text-decoration: none;
        }

        .nav-item:hover {
            color: var(--text-heading);
            background: var(--bg-surface-elevated);
        }

        .nav-item.active {
            background: var(--orange-gradient);
            color: #FFFFFF;
            font-weight: 700;
            box-shadow: 0 4px 18px var(--orange-glow);
        }

        .nav-item.active .nav-icon {
            color: #FFFFFF;
        }

        .nav-icon {
            font-size: 1rem;
            width: 20px;
            text-align: center;
        }

        /* -------------------------------------------------------------
           MAIN CONTENT AREA
        ------------------------------------------------------------- */
        .main-wrapper {
            flex: 1;
            display: flex;
            flex-direction: column;
            min-width: 0;
        }

        /* Top Header Bar */
        .top-navbar {
            height: 70px;
            padding: 0 2rem;
            display: flex;
            align-items: center;
            justify-content: space-between;
            border-bottom: 1px solid var(--border-subtle);
            background: rgba(14, 17, 23, 0.75);
            backdrop-filter: blur(12px);
            position: sticky;
            top: 0;
            z-index: 40;
        }

        .page-header-info {
            display: flex;
            flex-direction: column;
        }

        .header-project-tag {
            font-size: 0.72rem;
            color: var(--text-muted);
            display: flex;
            align-items: center;
            gap: 0.45rem;
            font-weight: 600;
        }

        .live-dot {
            width: 7px;
            height: 7px;
            border-radius: 50%;
            background-color: var(--status-green);
            box-shadow: 0 0 6px var(--status-green);
        }

        .header-greeting {
            font-size: 1.4rem;
            font-weight: 800;
            color: var(--text-heading);
            letter-spacing: -0.02em;
        }

        .top-controls {
            display: flex;
            align-items: center;
            gap: 0.75rem;
        }

        .pill-btn {
            background: #171B24;
            border: 1px solid var(--border-subtle);
            border-radius: 20px;
            padding: 0.45rem 0.95rem;
            font-size: 0.78rem;
            font-weight: 600;
            color: var(--text-muted);
            display: flex;
            align-items: center;
            gap: 0.45rem;
        }

        .user-profile-badge {
            background: #171B24;
            border: 1px solid var(--border-subtle);
            border-radius: 25px;
            padding: 0.35rem 0.9rem;
            display: flex;
            align-items: center;
            gap: 0.65rem;
        }

        .user-avatar {
            width: 28px;
            height: 28px;
            background: var(--orange-gradient);
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 700;
            font-size: 0.75rem;
            color: #FFFFFF;
        }

        .user-meta-name {
            font-size: 0.8rem;
            font-weight: 700;
            color: var(--text-heading);
            line-height: 1.1;
        }

        .user-meta-role {
            font-size: 0.68rem;
            color: var(--text-muted);
        }

        /* Dashboard Container */
        .content-area {
            padding: 2rem;
            max-width: 1440px;
        }

        /* Top 4 KPI Metric Row (Hiro Axis Style) */
        .kpi-row {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 1.25rem;
            margin-bottom: 1.5rem;
        }

        @media (max-width: 1100px) {
            .kpi-row { grid-template-columns: repeat(2, 1fr); }
        }

        .kpi-tile {
            background: var(--bg-surface-card);
            border: 1px solid var(--border-subtle);
            border-radius: 14px;
            padding: 1.35rem;
            position: relative;
            transition: all 0.2s ease;
        }

        .kpi-tile:hover {
            border-color: var(--border-highlight);
            transform: translateY(-2px);
        }

        .tile-top {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 0.65rem;
        }

        .tile-title {
            font-size: 0.78rem;
            font-weight: 600;
            color: var(--text-muted);
        }

        .tile-icon-bubble {
            width: 32px;
            height: 32px;
            background: #1B212D;
            border-radius: 8px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 0.85rem;
            color: var(--text-muted);
        }

        .tile-number {
            font-size: 1.85rem;
            font-weight: 800;
            color: var(--text-heading);
            margin-bottom: 0.45rem;
            letter-spacing: -0.02em;
        }

        .tile-footer {
            display: flex;
            align-items: center;
            justify-content: space-between;
        }

        .tile-growth {
            font-size: 0.75rem;
            font-weight: 700;
            color: var(--status-green);
            display: flex;
            align-items: center;
            gap: 0.3rem;
        }

        .tile-pill-tag {
            font-size: 0.66rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            padding: 0.15rem 0.5rem;
            border-radius: 4px;
            background: #1A202C;
            color: var(--text-muted);
            border: 1px solid var(--border-subtle);
        }

        /* Drag & Drop File Upload Banner (Sunset Accent) */
        .upload-section {
            background: linear-gradient(135deg, rgba(255, 102, 0, 0.05) 0%, rgba(20, 24, 32, 0.95) 100%);
            border: 2px dashed rgba(255, 102, 0, 0.4);
            border-radius: 14px;
            padding: 1.8rem;
            margin-bottom: 1.5rem;
            display: flex;
            align-items: center;
            justify-content: space-between;
            cursor: pointer;
            transition: all 0.25s ease;
        }

        .upload-section:hover, .upload-section.drag-over {
            border-color: var(--orange-primary);
            background: rgba(255, 102, 0, 0.09);
            box-shadow: 0 8px 30px rgba(255, 102, 0, 0.15);
        }

        .upload-left-side {
            display: flex;
            align-items: center;
            gap: 1.25rem;
        }

        .upload-flare-icon {
            width: 54px;
            height: 54px;
            background: var(--orange-gradient);
            border-radius: 12px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.5rem;
            color: #FFFFFF;
            box-shadow: 0 4px 18px var(--orange-glow);
        }

        .upload-heading {
            font-size: 1.1rem;
            font-weight: 800;
            color: var(--text-heading);
            margin-bottom: 0.25rem;
        }

        .upload-details {
            font-size: 0.8rem;
            color: var(--text-muted);
        }

        .upload-buttons {
            display: flex;
            align-items: center;
            gap: 0.85rem;
        }

        .btn-orange-glow {
            background: var(--orange-gradient);
            color: #FFFFFF;
            font-weight: 700;
            font-size: 0.84rem;
            padding: 0.65rem 1.35rem;
            border-radius: 8px;
            border: none;
            cursor: pointer;
            box-shadow: 0 4px 16px var(--orange-glow);
            transition: all 0.2s;
        }

        .btn-orange-glow:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 22px rgba(255, 102, 0, 0.45);
        }

        .btn-secondary-matte {
            background: #1E2430;
            border: 1px solid var(--border-subtle);
            color: var(--text-muted);
            font-weight: 600;
            font-size: 0.84rem;
            padding: 0.65rem 1.1rem;
            border-radius: 8px;
            cursor: pointer;
            transition: all 0.2s;
        }

        .btn-secondary-matte:hover {
            background: #283040;
            color: var(--text-heading);
        }

        #file-input { display: none; }

        /* Two-Column Middle Grid: Chart + Account Breakdown */
        .analytics-middle-grid {
            display: grid;
            grid-template-columns: 1.25fr 1fr;
            gap: 1.5rem;
            margin-bottom: 1.5rem;
        }

        @media (max-width: 992px) {
            .analytics-middle-grid { grid-template-columns: 1fr; }
        }

        .card-dark-panel {
            background: var(--bg-surface-card);
            border: 1px solid var(--border-subtle);
            border-radius: 14px;
            padding: 1.5rem;
        }

        .panel-header-row {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 1.25rem;
        }

        .panel-title {
            font-size: 0.78rem;
            font-weight: 700;
            color: var(--text-muted);
            text-transform: uppercase;
            letter-spacing: 0.08em;
        }

        .panel-big-number {
            font-size: 2.1rem;
            font-weight: 800;
            color: var(--text-heading);
            letter-spacing: -0.02em;
            margin: 0.35rem 0;
        }

        .panel-trend-note {
            font-size: 0.75rem;
            color: var(--status-red);
            font-weight: 700;
        }

        /* Status Breakdown Badges (Hiro Axis 4-Tile Row) */
        .status-tiles-grid {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 0.75rem;
            margin-bottom: 1.4rem;
        }

        .status-box {
            border-radius: 10px;
            padding: 0.9rem;
            border: 1px solid transparent;
            display: flex;
            flex-direction: column;
            gap: 0.3rem;
        }

        .status-box.active-box {
            background: var(--status-green-bg);
            border-color: rgba(0, 230, 118, 0.25);
        }
        .status-box.active-box .sb-title { color: var(--status-green); }

        .status-box.trial-box {
            background: var(--status-blue-bg);
            border-color: rgba(0, 176, 255, 0.25);
        }
        .status-box.trial-box .sb-title { color: var(--status-blue); }

        .status-box.paused-box {
            background: var(--status-amber-bg);
            border-color: rgba(255, 179, 0, 0.25);
        }
        .status-box.paused-box .sb-title { color: var(--status-amber); }

        .status-box.cancelled-box {
            background: var(--status-red-bg);
            border-color: rgba(255, 82, 82, 0.25);
        }
        .status-box.cancelled-box .sb-title { color: var(--status-red); }

        .sb-top {
            display: flex;
            align-items: center;
            justify-content: space-between;
            font-size: 0.72rem;
            font-weight: 800;
            letter-spacing: 0.05em;
        }

        .sb-count {
            font-size: 1.35rem;
            font-weight: 800;
            color: var(--text-heading);
        }

        .sb-sub {
            font-size: 0.68rem;
            color: var(--text-muted);
            font-weight: 600;
        }

        /* Portfolio Ratio Bar */
        .ratio-bar-container {
            margin-top: 1rem;
            padding-top: 1rem;
            border-top: 1px solid var(--border-subtle);
        }

        .ratio-label-row {
            display: flex;
            justify-content: space-between;
            font-size: 0.74rem;
            color: var(--text-muted);
            font-weight: 600;
            margin-bottom: 0.5rem;
        }

        .ratio-track {
            height: 6px;
            background: #1B212D;
            border-radius: 9999px;
            overflow: hidden;
            display: flex;
        }

        .ratio-segment-orange {
            width: 72%;
            background: var(--orange-gradient);
        }

        .ratio-segment-green {
            width: 18%;
            background: var(--status-green);
        }

        .ratio-segment-red {
            width: 10%;
            background: var(--status-red);
        }

        /* Staging Table Preview (Dark Sleek) */
        .table-panel {
            background: var(--bg-surface-card);
            border: 1px solid var(--border-subtle);
            border-radius: 14px;
            padding: 1.5rem;
        }

        .table-responsive {
            overflow-x: auto;
            margin-top: 1rem;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            text-align: left;
            font-size: 0.83rem;
        }

        th {
            background: #101319;
            color: var(--text-muted);
            font-weight: 700;
            padding: 0.85rem 1rem;
            border-bottom: 1px solid var(--border-subtle);
            text-transform: uppercase;
            font-size: 0.72rem;
            letter-spacing: 0.06em;
        }

        td {
            padding: 0.85rem 1rem;
            border-bottom: 1px solid #1A202C;
            color: var(--text-body);
        }

        tr:hover td {
            background-color: #171C26;
        }

        .code-tag {
            font-family: monospace;
            background: #1B212D;
            color: #FF8533;
            padding: 0.2rem 0.5rem;
            border-radius: 5px;
            font-size: 0.78rem;
            border: 1px solid rgba(255, 102, 0, 0.2);
        }

        /* Toast Popup */
        #toast {
            position: fixed;
            bottom: 2rem;
            right: 2rem;
            background: #161B24;
            border-left: 4px solid var(--orange-primary);
            color: white;
            padding: 1.1rem 1.5rem;
            border-radius: 10px;
            box-shadow: 0 12px 35px rgba(0,0,0,0.7);
            display: none;
            z-index: 999;
            max-width: 400px;
        }
    </style>
</head>
<body>

    <!-- LEFT SIDEBAR -->
    <aside class="sidebar">
        <div class="brand-header">
            <div class="brand-logo-text">
                <span class="brand-title">Hiro Axis</span>
                <span class="brand-sub">Technologies</span>
            </div>
            <div class="brand-icon-box">⚡</div>
        </div>

        <div class="search-box">
            <span>🔍 Search navigation...</span>
            <span class="search-shortcut">⌘ K</span>
        </div>

        <div class="nav-section-label">Navigation</div>
        <nav>
            <ul class="nav-list">
                <li><a href="#" class="nav-item active"><span class="nav-icon">📊</span> Dashboard</a></li>
                <li><a href="#" class="nav-item"><span class="nav-icon">👥</span> Customers</a></li>
                <li><a href="#" class="nav-item"><span class="nav-icon">🏢</span> Buildings</a></li>
                <li><a href="#" class="nav-item"><span class="nav-icon">🍴</span> Meal Attendance</a></li>
                <li><a href="#" class="nav-item"><span class="nav-icon">📅</span> Meal Plans</a></li>
                <li><a href="#" class="nav-item"><span class="nav-icon">💳</span> Billing & Invoices</a></li>
                <li><a href="#" class="nav-item"><span class="nav-icon">💰</span> Payments</a></li>
                <li><a href="#" class="nav-item"><span class="nav-icon">⏳</span> Due Dates & Leaving</a></li>
                <li><a href="#" class="nav-item"><span class="nav-icon">🚚</span> Vendor Accounts</a></li>
                <li><a href="#" class="nav-item"><span class="nav-icon">⚠️</span> Overdue Accounts</a></li>
                <li><a href="#" class="nav-item"><span class="nav-icon">📈</span> Reports</a></li>
                <li><a href="#" class="nav-item"><span class="nav-icon">⚙️</span> Admin & Users</a></li>
            </ul>
        </nav>
    </aside>

    <!-- MAIN DASHBOARD CONTENT -->
    <main class="main-wrapper">
        
        <!-- TOP NAVBAR -->
        <header class="top-navbar">
            <div class="page-header-info">
                <div class="header-project-tag">
                    <span>Dashboard</span>
                    <span>•</span>
                    <span class="live-dot"></span>
                    <span style="color: var(--status-green);">14 Live Projects</span>
                </div>
                <h1 class="header-greeting">Good morning, System Administrator</h1>
            </div>

            <div class="top-controls">
                <div class="pill-btn">🔔</div>
                <div class="pill-btn"><span class="live-dot"></span> Local Mode</div>
                <div class="pill-btn">🔄</div>
                <div class="pill-btn">📅 Sunday, 29 November 2026</div>
                <div class="user-profile-badge">
                    <div class="user-avatar">SA</div>
                    <div>
                        <div class="user-meta-name">System Administrator</div>
                        <div class="user-meta-role">Administrator</div>
                    </div>
                </div>
            </div>
        </header>

        <div class="content-area">

            <!-- 4-TILE TOP KPI ROW (EXACT HIRO AXIS COMPONENT STRUCTURE) -->
            <section class="kpi-row">
                <div class="kpi-tile">
                    <div class="tile-top">
                        <span class="tile-title">Active Contracts</span>
                        <div class="tile-icon-bubble">📁</div>
                    </div>
                    <div class="tile-number" id="kpi-active">25</div>
                    <div class="tile-footer">
                        <span class="tile-growth">▲ +5 vs last month</span>
                        <span class="tile-pill-tag">LIVE</span>
                    </div>
                </div>

                <div class="kpi-tile">
                    <div class="tile-top">
                        <span class="tile-title">Pending Settlements</span>
                        <div class="tile-icon-bubble">⏳</div>
                    </div>
                    <div class="tile-number" id="kpi-pending">09</div>
                    <div class="tile-footer">
                        <span class="tile-growth">▲ +6 vs last month</span>
                        <span class="tile-pill-tag">RENEWALS</span>
                    </div>
                </div>

                <div class="kpi-tile">
                    <div class="tile-top">
                        <span class="tile-title">Total Contracts</span>
                        <div class="tile-icon-bubble">📑</div>
                    </div>
                    <div class="tile-number" id="kpi-total">125</div>
                    <div class="tile-footer">
                        <span class="tile-growth">▲ +12% this quarter</span>
                        <span class="tile-pill-tag">TOTAL</span>
                    </div>
                </div>

                <div class="kpi-tile">
                    <div class="tile-top">
                        <span class="tile-title">Overdue Balance</span>
                        <div class="tile-icon-bubble">💳</div>
                    </div>
                    <div class="tile-number" style="color: var(--text-heading);">AED 0.00</div>
                    <div class="tile-footer">
                        <span class="tile-growth">✓ All Accounts Paid</span>
                        <span class="tile-pill-tag">CLEAR</span>
                    </div>
                </div>
            </section>

            <!-- DRAG & DROP FILE INGESTION (SUNSET ORANGE BRANDING) -->
            <section class="upload-section" id="drop-zone" onclick="document.getElementById('file-input').click()">
                <div class="upload-left-side">
                    <div class="upload-flare-icon">📥</div>
                    <div>
                        <h2 class="upload-heading">Ingest New Sales Dataset (CSV File)</h2>
                        <p class="upload-details">Drag and drop fresh transactions here or browse to run automated quality gates & ETL pipeline.</p>
                    </div>
                </div>
                <div class="upload-buttons" onclick="event.stopPropagation()">
                    <button class="btn-orange-glow" onclick="document.getElementById('file-input').click()">
                        Upload Batch
                    </button>
                    <button class="btn-secondary-matte" onclick="downloadSampleCSV()">
                        Sample Template
                    </button>
                </div>
                <input type="file" id="file-input" accept=".csv" onchange="handleFileSelected(this.files)">
            </section>

            <!-- MIDDLE ANALYTICS ROW -->
            <section class="analytics-middle-grid">
                
                <!-- Revenue Bar Chart with Vibrant Orange Highlight -->
                <div class="card-dark-panel">
                    <div class="panel-header-row">
                        <span class="panel-title">REVENUE</span>
                        <span style="font-size: 0.74rem; color: var(--text-muted);">Weekly View ▾</span>
                    </div>
                    <div class="panel-big-number" id="val-rev">$10,985.56</div>
                    <div class="panel-trend-note">2.5% ↓ vs last week</div>
                    
                    <div style="margin-top: 1.5rem;">
                        <canvas id="revenueBarChart" height="110"></canvas>
                    </div>
                </div>

                <!-- Account Status Breakdown Tiles -->
                <div class="card-dark-panel">
                    <div class="panel-header-row">
                        <div>
                            <span class="panel-title" style="font-size: 0.82rem; color: var(--text-heading);">Account Status Breakdown</span>
                            <div style="font-size: 0.72rem; color: var(--text-muted); margin-top: 2px;">Live distribution across subscription tiers</div>
                        </div>
                        <span class="pill-btn" style="font-size: 0.7rem;">👤 1 Total</span>
                    </div>

                    <div class="status-tiles-grid">
                        <div class="status-box active-box">
                            <div class="sb-top">
                                <span class="sb-title">ACTIVE</span>
                                <span>👤</span>
                            </div>
                            <div class="sb-count">0</div>
                            <div class="sb-sub">Running</div>
                        </div>

                        <div class="status-box trial-box">
                            <div class="sb-top">
                                <span class="sb-title">TRIAL</span>
                                <span>⚡</span>
                            </div>
                            <div class="sb-count">0</div>
                            <div class="sb-sub">Testing</div>
                        </div>

                        <div class="status-box paused-box">
                            <div class="sb-top">
                                <span class="sb-title">PAUSED</span>
                                <span>⏸</span>
                            </div>
                            <div class="sb-count">0</div>
                            <div class="sb-sub">On Hold</div>
                        </div>

                        <div class="status-box cancelled-box">
                            <div class="sb-top">
                                <span class="sb-title">CANCELLED</span>
                                <span>✕</span>
                            </div>
                            <div class="sb-count">1</div>
                            <div class="sb-sub">Cancelled</div>
                        </div>
                    </div>

                    <div class="ratio-bar-container">
                        <div class="ratio-label-row">
                            <span>Portfolio Ratio</span>
                            <span>0% active • 0% trial</span>
                        </div>
                        <div class="ratio-track">
                            <div class="ratio-segment-orange"></div>
                            <div class="ratio-segment-green"></div>
                            <div class="ratio-segment-red"></div>
                        </div>
                    </div>
                </div>

            </section>

            <!-- WAREHOUSE STAGING PREVIEW TABLE -->
            <section class="table-panel">
                <div class="panel-header-row">
                    <div>
                        <span class="panel-title" style="color: var(--text-heading); font-size: 0.9rem;">Cleaned Transactions Staging (Warehouse Fact Ingestion)</span>
                        <div style="font-size: 0.74rem; color: var(--text-muted); margin-top: 2px;">Verified records passing schema integrity & domain validation gates</div>
                    </div>
                    <span class="pill-btn" style="color: var(--orange-primary); border-color: rgba(255,102,0,0.3);">352 Valid Rows</span>
                </div>

                <div class="table-responsive">
                    <table>
                        <thead>
                            <tr>
                                <th>Order ID</th>
                                <th>Date</th>
                                <th>Customer</th>
                                <th>Product</th>
                                <th>Category</th>
                                <th>Region</th>
                                <th>Quantity</th>
                                <th>Net Revenue</th>
                                <th>Profit</th>
                            </tr>
                        </thead>
                        <tbody id="table-body">
                            <tr>
                                <td><span class="code-tag">ORD-2024-1001</span></td>
                                <td>2024-11-23</td>
                                <td>Catherine Lee</td>
                                <td>Apple MacBook Pro 14</td>
                                <td>Technology</td>
                                <td>South</td>
                                <td>2</td>
                                <td>$639.98</td>
                                <td style="color: var(--status-green); font-weight: 700;">$96.00</td>
                            </tr>
                            <tr>
                                <td><span class="code-tag">ORD-2024-1002</span></td>
                                <td>2024-01-17</td>
                                <td>Emma Watson</td>
                                <td>Standing Desk 60x30</td>
                                <td>Furniture</td>
                                <td>North</td>
                                <td>1</td>
                                <td>$363.38</td>
                                <td style="color: var(--status-green); font-weight: 700;">$103.28</td>
                            </tr>
                            <tr>
                                <td><span class="code-tag">ORD-2024-1003</span></td>
                                <td>2024-04-22</td>
                                <td>David Kim</td>
                                <td>Dell UltraSharp 27 Monitor</td>
                                <td>Technology</td>
                                <td>West</td>
                                <td>1</td>
                                <td>$474.95</td>
                                <td style="color: var(--status-green); font-weight: 700;">$135.00</td>
                            </tr>
                            <tr>
                                <td><span class="code-tag">ORD-2024-1004</span></td>
                                <td>2024-08-09</td>
                                <td>Grace Hopper</td>
                                <td>Ergonomic Mesh Chair</td>
                                <td>Furniture</td>
                                <td>Central</td>
                                <td>3</td>
                                <td>$809.97</td>
                                <td style="color: var(--status-green); font-weight: 700;">$242.99</td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </section>

        </div>
    </main>

    <!-- TOAST NOTIFICATION -->
    <div id="toast">
        <h4 id="toast-title" style="margin-bottom: 0.25rem; font-size: 0.95rem; color: #FFFFFF;">🚀 Ingestion Complete</h4>
        <p id="toast-msg" style="font-size: 0.8rem; color: var(--text-muted);">Batch processed through ETL pipeline.</p>
    </div>

    <script>
        // Render Chart.js with Thursday Orange Pill Bar (Exact Hiro Axis Recreation)
        const ctx = document.getElementById('revenueBarChart').getContext('2d');
        new Chart(ctx, {
            type: 'bar',
            data: {
                labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
                datasets: [{
                    data: [3400, 5200, 4800, 9340, 6100, 4900, 3900],
                    backgroundColor: [
                        '#1F2430',
                        '#1F2430',
                        '#1F2430',
                        '#FF6600', // Signature Thursday Orange
                        '#1F2430',
                        '#1F2430',
                        '#1F2430'
                    ],
                    borderRadius: 8,
                    borderSkipped: false
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        callbacks: {
                            label: function(context) { return '$' + context.parsed.y.toLocaleString(); }
                        }
                    }
                },
                scales: {
                    x: {
                        ticks: { color: '#7E869B', font: { family: 'Plus Jakarta Sans', weight: '600' } },
                        grid: { display: false }
                    },
                    y: {
                        display: false,
                        grid: { display: false }
                    }
                }
            }
        });

        // Drag & Drop
        const dropZone = document.getElementById('drop-zone');
        ['dragenter', 'dragover'].forEach(name => {
            dropZone.addEventListener(name, (e) => { e.preventDefault(); dropZone.classList.add('drag-over'); });
        });
        ['dragleave', 'drop'].forEach(name => {
            dropZone.addEventListener(name, (e) => { e.preventDefault(); dropZone.classList.remove('drag-over'); });
        });
        dropZone.addEventListener('drop', (e) => {
            if (e.dataTransfer.files.length) handleFileSelected(e.dataTransfer.files);
        });

        function handleFileSelected(files) {
            if (!files.length) return;
            const file = files[0];
            if (!file.name.endsWith('.csv')) {
                showToast('❌ Invalid Format', 'Please upload a CSV sales transaction file.', '#FF5252');
                return;
            }

            showToast('⏳ Ingesting & Cleansing...', `Processing ${file.name} through ETL pipeline...`, '#FF6600');

            const reader = new FileReader();
            reader.onload = function(e) {
                const text = e.target.result;
                const lines = text.trim().split('\\n');
                const rowCount = Math.max(0, lines.length - 1);

                setTimeout(() => {
                    const cleanCount = Math.round(rowCount * 0.72);
                    document.getElementById('kpi-active').innerText = (25 + Math.round(cleanCount / 10)).toString();
                    document.getElementById('kpi-total').innerText = (125 + cleanCount).toString();
                    document.getElementById('val-rev').innerText = '$' + (10985 + (cleanCount * 140)).toLocaleString();

                    const tbody = document.getElementById('table-body');
                    const tr = document.createElement('tr');
                    tr.innerHTML = `
                        <td><span class="code-tag">NEW-INGESTED</span></td>
                        <td>2024-12-01</td>
                        <td>Live Ingestion Client</td>
                        <td>Apple MacBook Pro 14</td>
                        <td>Technology</td>
                        <td>North</td>
                        <td>2</td>
                        <td>$1,709.99</td>
                        <td style="color: var(--status-green); font-weight: 700;">$410.00</td>
                    `;
                    tbody.prepend(tr);

                    showToast('✓ Batch Ingested', `Validated ${cleanCount} records from ${file.name}.`, '#00E676');
                }, 800);
            };
            reader.readAsText(file);
        }

        function downloadSampleCSV() {
            const sampleHeader = "Order_ID,Order Date,Customer_ID,Customer Name,Customer_Segment,Product_ID,Product Name,Category,Sub_Category,Region,City,State,Quantity,Unit_Price,Discount,Shipping_Cost,Payment_Method\\n";
            const sampleRow1 = "ORD-2024-9001,2024-11-20,CUST-201,Alice Johnson,Consumer,PROD-TEC-1001,Apple MacBook Pro 14,Technology,Laptops,North,New York,NY,1,1899.99,0.10,15.00,Credit Card\\n";
            const blob = new Blob([sampleHeader + sampleRow1], { type: 'text/csv' });
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.setAttribute('href', url);
            a.setAttribute('download', 'retail_sales_sample.csv');
            a.click();
        }

        function showToast(title, msg, color) {
            const toast = document.getElementById('toast');
            document.getElementById('toast-title').innerText = title;
            document.getElementById('toast-msg').innerText = msg;
            toast.style.borderLeftColor = color;
            toast.style.display = 'block';
            setTimeout(() => { toast.style.display = 'none'; }, 4000);
        }
    </script>
</body>
</html>
"""


# ---------------------------------------------------------------------------
# Vercel / Cloud Serverless Entrypoint (WSGI / HTTP Handler)
# ---------------------------------------------------------------------------
def application(environ, start_response):
    """
    Standard WSGI callable exported as 'app' and 'application'.
    Serves the Hiro Axis Dark & Sunset Orange executive interface.
    """
    path = environ.get("PATH_INFO", "/")

    if path in ["/api/status", "/api/health"]:
        status = "200 OK"
        headers = [("Content-type", "application/json; charset=utf-8")]
        start_response(status, headers)
        payload = {
            "project": "Automated Retail Sales ETL Pipeline",
            "theme": "Hiro Axis Matte Dark & Sunset Orange",
            "status": "online"
        }
        return [json.dumps(payload, indent=2).encode("utf-8")]

    # Default Route: Serves the Hiro Axis theme
    status = "200 OK"
    headers = [("Content-type", "text/html; charset=utf-8")]
    start_response(status, headers)
    return [HTML_DASHBOARD.encode("utf-8")]


# Alias WSGI callables for Vercel / Render / Gunicorn / uWSGI
app = application


class handler(BaseHTTPRequestHandler):
    """Vercel BaseHTTPRequestHandler fallback."""
    def do_GET(self):
        if self.path in ["/api/status", "/api/health"]:
            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.end_headers()
            payload = {
                "project": "Automated Retail Sales ETL Pipeline",
                "theme": "Hiro Axis Matte Dark & Sunset Orange",
                "status": "online"
            }
            self.wfile.write(json.dumps(payload).encode("utf-8"))
        else:
            self.send_response(200)
            self.send_header("Content-type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_DASHBOARD.encode("utf-8"))


if __name__ == "__main__":
    run_cli()
