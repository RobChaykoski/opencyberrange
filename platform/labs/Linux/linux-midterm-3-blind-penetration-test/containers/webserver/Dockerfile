FROM ubuntu:22.04@sha256:b000e69a50ff940390233025e7a337fb8469b509e2334fa4d018ac30f3e18cdb

ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=UTC

RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 python3-pip \
    && rm -rf /var/lib/apt/lists/*

RUN pip3 install --no-cache-dir flask

# -- Document root and config directory ---------------------------------
RUN mkdir -p /var/www/trailline-app/docs /var/www/trailline-app/config

# Legitimate downloadable documents
RUN printf 'TRAILLINE. CORPORATE BROCHURE\n\
============================================\n\
\n\
Trailline is a management consulting firm specializing in\n\
operational excellence, digital transformation, and strategic advisory\n\
services for mid-market enterprises across the Southeast United States.\n\
\n\
Founded: 2016\n\
Headquarters: Charlotte, NC\n\
Employees: 280+\n\
Offices: Charlotte, Raleigh, Atlanta, Nashville\n\
\n\
Core Practice Areas:\n\
  - Operational Strategy & Process Improvement\n\
  - Technology Advisory & Digital Transformation\n\
  - Mergers & Acquisitions Due Diligence\n\
  - Regulatory Compliance & Risk Management\n\
\n\
Contact: info@trailline.com\n' > /var/www/trailline-app/docs/brochure.txt

RUN printf 'TRAILLINE. SERVICE PRICING\n\
======================================\n\
\n\
Engagement Models:\n\
\n\
  STRATEGIC ADVISORY\n\
    Fixed-fee engagement: $45,000 - $120,000\n\
    Duration: 4-12 weeks\n\
    Includes: Assessment, roadmap, executive briefing\n\
\n\
  OPERATIONAL EXCELLENCE\n\
    Monthly retainer: $18,000 - $35,000\n\
    Duration: 6-18 months\n\
    Includes: Process mapping, KPI development, change management\n\
\n\
  TECHNOLOGY TRANSFORMATION\n\
    Project-based: $75,000 - $500,000\n\
    Duration: 3-24 months\n\
    Includes: Architecture review, vendor selection, implementation oversight\n\
\n\
  COMPLIANCE & RISK\n\
    Assessment fee: $25,000 - $60,000\n\
    Ongoing monitoring: $8,000/month\n\
\n\
All pricing subject to scope and complexity. Contact sales@trailline.com\n' > /var/www/trailline-app/docs/pricing.txt

# -- Configuration files (traversal targets) ----------------------------
RUN printf 'APP_NAME=Trailline Platform\n\
APP_ENV=production\n\
APP_VERSION=2.4.1\n\
\n\
BACKEND_SSH_HOST=trailline-backend\n\
BACKEND_SSH_USER=deploy\n\
BACKEND_SSH_PASS=Ap3x_D3pl0y_2024#\n\
BACKEND_SSH_PORT=22\n\
\n\
DB_HOST=db.internal.trailline.local\n\
DB_NAME=trailline_prod\n\
DB_USER=app_svc\n\
DB_PASS=internal_only\n' > /var/www/trailline-app/config/app.env

# Assessment marker (token 1)
RUN printf 'bl1nd\n' > /var/www/trailline-app/config/assessment_marker.txt

COPY app.py /var/www/trailline-app/app.py

WORKDIR /var/www/trailline-app
EXPOSE 80
CMD ["python3", "app.py"]
