# fr-CA terminology glossary (starter)

This file is the single source of truth for Quebec French UI strings, emails,
and legal-document wording. Every translator (agency, MT post-editor, or
Weblate volunteer) must read this file before contributing.

## How to use this glossary

- **Status column.** *GDT* means the term is listed in the OQLF *Grand
  dictionnaire terminologique* or the OQLF *Vocabulaire de la sécurité
  informatique*. *Suggested* means it follows standard Quebec usage but should
  be validated against the GDT before it ships in legal documents. UI-only
  terms can ship with *Suggested* status; contracts and privacy policies should
  use only validated terms.
- **Before adding a new term, search the GDT first.** If no official term
  exists, keep the English term invariable and record that decision here so
  translators do not invent competing equivalents.
- **Locale code: fr-CA.** Never let fr-FR spellings slip in (see Conventions
  below).

## Conventions

- **Quebec French, not France French.** Use *courriel* (email), *clavardage*
  (chat), *trousse* (kit). Watch for fr-FR leakage from machine translation.
- **Punctuation.** A thin non-breaking space precedes `:` `;` `!` `?` and sits
  inside guillemets (« like this »). Modern Quebec UI practice increasingly
  accepts English-style spacing in buttons and inputs, but pick one rule and
  apply it everywhere.
- **Capitalization.** English UI uses Title Case; French uses sentence case.
  "Create New Lab" becomes "Créer un nouveau laboratoire".
- **Acronyms stay.** SIEM, VPN, XSS, RLS keep their acronym even where a French
  expansion exists. Expand on first use: "SIEM (gestion des informations et des
  événements de sécurité)".
- **Inclusive forms.** For a Quebec education audience, prefer doublet forms:
  "l'apprenant ou l'apprenante", or neutral formulations ("les participantes").
  Avoid mid-dot écriture inclusive in public documents; school boards have
  mixed policies.
- **Infinitives for buttons.** "Delete" is "Supprimer", not "Supprimez".
- **No machine translation of legal text.** Contracts, ToS, privacy policy, and
  Law 25 notices go to an OTTIAQ-member translator only, using validated terms
  from this file.

## Fundamentals

| English | fr-CA | Status | Notes |
|---|---|---|---|
| cybersecurity | cybersécurité | GDT | feminine |
| information security | sécurité de l'information | GDT | |
| threat | menace | GDT | |
| threat actor | acteur de menace | GDT | |
| risk | risque | GDT | |
| vulnerability | vulnérabilité | GDT | |
| attack | attaque | GDT | |
| attack surface | surface d'attaque | GDT | |
| defense in depth | défense en profondeur | GDT | |
| least privilege | moindre privilège | GDT | "principe du moindre privilège" |
| hardening | durcissement | GDT | "durcissement (d'un système)" |
| best practice | pratique exemplaire | GDT | not "meilleure pratique" in Quebec usage |
| awareness (training) | sensibilisation | GDT | "formation de sensibilisation" |

## Malware and attacks

| English | fr-CA | Status | Notes |
|---|---|---|---|
| malware | programme malveillant | GDT | "logiciel malveillant" also accepted; pick one, prefer GDT vocab form |
| ransomware | rançongiciel | GDT | GDT headword is "logiciel rançonneur"; *rançongiciel* is the listed synonym and the common Quebec form |
| phishing | hameçonnage | GDT | "filoutage" also listed; *hameçonnage* is dominant |
| spear phishing | hameçonnage ciblé | Suggested | |
| social engineering | ingénierie sociale | GDT | |
| brute force (attack) | attaque par force brute | GDT | |
| denial of service | déni de service | GDT | |
| distributed denial of service (DDoS) | attaque par déni de service distribué | GDT | keep "DDoS" acronym in UI |
| zero-day (vulnerability) | faille zero-day | Suggested | "faille jour zéro" appears in Canadian government text; validate before legal use |
| exploit | code d'exploitation | GDT | "exploit" kept as loanword in practice; keep invariable |
| payload | charge utile | GDT | |
| backdoor | porte dérobée | GDT | |
| trojan | cheval de Troie | GDT | |
| botnet | botnet | GDT | invariable loanword; "réseau de robots" exists but is rare |
| rootkit | rootkit | GDT | invariable |
| keylogger | enregistreur de frappe | GDT | |
| privilege escalation | élévation de privilèges | GDT | |
| lateral movement | déplacement latéral | Suggested | used in Canadian government advisories |
| data exfiltration | exfiltration de données | Suggested | |
| SQL injection | injection SQL | GDT | |
| cross-site scripting (XSS) | script intersites | GDT | keep "XSS" acronym |
| man-in-the-middle | attaque de l'homme du milieu | Suggested | common Quebec/Canadian usage; validate |
| supply chain (attack) | chaîne d'approvisionnement | GDT | "attaque de la chaîne d'approvisionnement" |
| data breach | violation de données | GDT | "attaque aux renseignements personnels" is the Law 25 flavour; *violation de données* for general use |

## Defense and operations

| English | fr-CA | Status | Notes |
|---|---|---|---|
| firewall | pare-feu | GDT | invariable plural: des pare-feu |
| encryption | chiffrement | GDT | |
| decryption | déchiffrement | GDT | |
| encryption at rest | chiffrement au repos | Suggested | |
| (digital) certificate | certificat (numérique) | GDT | |
| public key / private key | clé publique / clé privée | GDT | |
| hashing | hachage | GDT | |
| checksum | somme de contrôle | GDT | |
| patch | correctif | GDT | "appliquer un correctif" |
| sandbox | bac à sable | GDT | |
| backup | sauvegarde | GDT | |
| restore | restauration | GDT | |
| log | journal | GDT | "journaux d'événements"; never "log" in UI |
| monitoring | surveillance | GDT | |
| audit | vérification | GDT | "audit" also accepted in Quebec usage |
| incident response | réponse aux incidents | GDT | |
| digital forensics | informatique judiciaire | Suggested | "criminalistique numérique" also used; validate |
| vulnerability scan | analyse de vulnérabilités | GDT | |
| penetration test | test d'intrusion | GDT | |
| intrusion detection system (IDS) | système de détection d'intrusions | GDT | |
| SIEM | SIEM | Suggested | expansion: gestion des informations et des événements de sécurité |
| SOC | SOC | Suggested | expansion: centre des opérations de sécurité |
| threat hunting | chasse aux menaces | Suggested | English often kept; validate with reviewers |
| playbook | scénario d'intervention | Suggested | validate; "playbook" widely kept |
| tabletop exercise | exercice de simulation | Suggested | |
| multi-factor authentication (MFA) | authentification multifacteur | GDT | |
| password | mot de passe | GDT | |
| passphrase | phrase de passe | Suggested | |
| personal information | renseignements personnels | Law 25 | the exact Quebec statutory term; never "données personnelles" in Quebec legal text |
| VPN | réseau privé virtuel | GDT | keep "VPN" |
| endpoint | terminal | GDT | "poste de travail" when meaning a workstation |
| honeypot | honeypot | Suggested | no settled Quebec equivalent; keep invariable |

## Blue team and ranges (OpenCyberRange domain)

| English | fr-CA | Status | Notes |
|---|---|---|---|
| red team / blue team | équipe rouge / équipe bleue | Suggested | validate; both calques are common |
| purple team | équipe violette | Suggested | validate; English often kept |
| capture the flag (CTF) | capture du drapeau | Suggested | |
| flag (CTF) | drapeau | Suggested | |
| challenge | défi | GDT | |
| scoring | pointage | Suggested | Quebec usage; "notation" for grading context |
| leaderboard | classement | Suggested | |
| lab | laboratoire | GDT | |
| exercise | exercice | GDT | |
| simulation | simulation | GDT | |
| incident timeline | chronologie de l'incident | Suggested | |
| after-action report | rapport d'expérience | Suggested | military origin (RAP in Canadian Forces); validate |

## Platform and teaching

| English | fr-CA | Status | Notes |
|---|---|---|---|
| virtual machine | machine virtuelle | GDT | |
| container | conteneur | GDT | |
| image (disk/container) | image | GDT | |
| snapshot | instantané | GDT | |
| network capture (PCAP) | capture réseau | Suggested | |
| tenant | locataire | GDT | multi-tenant: "architecture multi-locataire" |
| instructor | personne formatrice | Suggested | or "l'enseignant ou l'enseignante"; prefer neutral phrasing in UI |
| learner / student | apprenant, apprenante | Suggested | "élève" for K-12 context |
| course | cours | GDT | |
| module | module | GDT | |
| quiz | questionnaire | GDT | "test" also used |
| grading | notation | GDT | |
| progress | progression | GDT | |
| certificate of completion | attestation de réussite | Suggested | validate |
| self-hosted | autohébergé | Suggested | |
| wiki | wiki | GDT | invariable |

## Sources

- OQLF *Grand dictionnaire terminologique*, e.g. the *rançongiciel* /
  *logiciel rançonneur* entry
- OQLF *Vocabulaire de la sécurité informatique*
- TERMIUM Plus (Public Services and Procurement Canada) for pan-Canadian
  government usage
- Quebec Law 25 texts for "renseignements personnels" and privacy vocabulary

## Review process

1. New terms enter this file as *Suggested* with a note on where they were seen.
2. A fr-CA reviewer (or the agency translator) validates them against the GDT
   and flips them to *GDT* with a link in the Notes column.
3. Legal documents use only GDT- or Law 25-status terms.
4. Revisit before each fr-CA release; a conflict between this file and the
   translator wins only after the entry here is updated.
