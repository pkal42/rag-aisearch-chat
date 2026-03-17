"""Generate a large (4M+ character) HTML test document for chunking validation."""

import os
import json
from pathlib import Path

SAMPLE_DIR = Path(__file__).resolve().parent.parent / "sample_data"
OUTPUT_FILE = SAMPLE_DIR / "html" / "large_industrial_safety_manual.html"
METADATA_FILE = SAMPLE_DIR / "metadata.json"

# Target: ~4.2 million characters
TARGET_CHARS = 4_200_000

# Realistic section templates for an industrial safety manual
SECTIONS = [
    {
        "title": "Chemical Handling Procedures",
        "paragraphs": [
            "All chemical handling operations must be conducted in accordance with the facility's Chemical Hygiene Plan (CHP) as required by OSHA 29 CFR 1910.1450. Personnel handling hazardous chemicals must have completed the appropriate level of training, including Right-to-Know training, before being permitted to work with any regulated substance. The Chemical Hygiene Officer is responsible for maintaining current Safety Data Sheets (SDS) for every chemical present in the facility and ensuring they are readily accessible within 15 seconds of any work area where chemicals are used or stored.",
            "Before initiating any chemical transfer operation, operators must verify that all receiving containers are compatible with the chemical being transferred. Incompatible materials must never share storage cabinets, shelving units, or secondary containment systems. Oxidizers must be separated from flammable materials by a minimum distance of 20 feet or by a fire-rated barrier with a minimum rating of one hour. Acids must be segregated from bases, and organic peroxides must be stored in dedicated explosion-proof cabinets with temperature monitoring.",
            "Emergency eyewash and shower stations must be located within 10 seconds of travel time from any area where corrosive chemicals are handled. These stations must be inspected weekly to verify proper operation, and a full activation test must be conducted quarterly. Plumbed eyewash stations must deliver tepid water (60-100°F) at a minimum flow rate of 0.4 gallons per minute for a continuous 15-minute period. Inspection records must be maintained and available for review by regulatory agencies.",
            "All chemical waste must be properly characterized within 72 hours of generation and placed in appropriate satellite accumulation areas that are at or near the point of generation. No more than 55 gallons of hazardous waste, or one quart of acutely hazardous waste, may be accumulated in a satellite accumulation area. When these limits are reached, the waste must be moved to the facility's 90-day storage area within 3 days and properly labeled with the words 'Hazardous Waste' and the date accumulation began.",
            "Periodic monitoring of chemical exposure levels must be conducted using calibrated industrial hygiene equipment. Personal exposure monitoring using passive dosimeters or active sampling pumps must be performed at least annually for employees working with chemicals that have established Permissible Exposure Limits (PELs) or Threshold Limit Values (TLVs). Results exceeding 50% of the PEL require implementation of engineering controls or administrative procedures to reduce exposure levels.",
        ],
    },
    {
        "title": "Confined Space Entry Procedures",
        "paragraphs": [
            "A confined space is defined as any space that has limited openings for entry and exit, is large enough for an employee to enter and perform work, and is not designed for continuous occupancy. Permit-required confined spaces additionally contain or have the potential to contain a hazardous atmosphere, engulfment hazards, converging walls, or any other recognized serious safety or health hazard. Examples include storage tanks, process vessels, silos, pits, vaults, manholes, tunnels, and pipelines with diameters of 18 inches or greater.",
            "Before any entry into a permit-required confined space, a written entry permit must be completed by the Entry Supervisor. The permit must specify the space to be entered, the purpose of entry, the date and authorized duration, authorized entrants, attendants, and Entry Supervisors, hazards of the space, measures to isolate the space and eliminate or control hazards, acceptable entry conditions, results of atmospheric testing, rescue and emergency services available, communication procedures, and any additional permits such as hot work permits.",
            "Atmospheric testing must be performed in the following order: first for oxygen content (acceptable range 19.5% to 23.5%), then for combustible gases and vapors (not to exceed 10% of the Lower Explosive Limit), and finally for toxic air contaminants. Testing must be performed at multiple levels within the space—top, middle, and bottom—to account for stratification of gases. Continuous atmospheric monitoring must be maintained throughout the entry using calibrated direct-reading instruments with audible alarms set at action levels.",
            "The attendant must remain outside the confined space at all times during entry operations and must maintain continuous communication with authorized entrants. The attendant must monitor activities inside and outside the space to determine if it is safe for entrants to remain in the space, order entrants to evacuate immediately if a prohibited condition is detected, summon rescue services if an emergency occurs, and perform non-entry rescue procedures using retrieval equipment when entrants are unable to self-rescue.",
            "Rescue procedures must be established and practiced before any confined space entry. Non-entry rescue using mechanical retrieval systems (tripod and winch) is the preferred method. Where non-entry rescue is not feasible, the employer must ensure that rescue services are available and have practiced making rescues from spaces that are representative of the actual permit spaces from which rescue may be necessary. Rescue service capabilities must be evaluated annually.",
        ],
    },
    {
        "title": "Electrical Safety Standards",
        "paragraphs": [
            "All electrical work must comply with OSHA 29 CFR 1910 Subpart S and NFPA 70E standards for electrical safety in the workplace. Only qualified persons who have received training in and have demonstrated skills and knowledge in the construction and operation of electrical equipment and installations and the hazards involved may work on or near exposed energized electrical conductors or circuit parts. Unqualified persons must maintain a minimum approach distance as specified in the applicable NFPA 70E shock protection boundary tables.",
            "An energized electrical work permit is required for any work performed on energized conductors or circuit parts operating at 50 volts or greater. The permit must document the justification for not de-energizing the equipment, a description of the circuit and equipment to be worked on, the available incident energy at the specific work location, the shock and arc flash boundaries, the required personal protective equipment, and means employed to restrict the access of unqualified persons from the work area.",
            "Arc flash hazard analysis must be performed for all electrical equipment operating at 50 volts or greater to determine the arc flash boundary and the incident energy at the working distance. Equipment must be labeled with the available incident energy or required arc-rated clothing level, nominal system voltage, and arc flash boundary. The analysis must be updated whenever changes occur that could affect the results, and must be reviewed every five years at a minimum.",
            "Lockout/tagout procedures must be applied to all equipment maintenance activities where unexpected energization or startup of machines or equipment, or release of stored energy, could cause injury. Each authorized employee must apply their own individual lock and tag to each energy-isolating device. Locks must be individually keyed and shall not be master-keyed. Tags must include the identity of the employee, the date of application, and the reason for the lockout.",
            "Ground-fault circuit interrupter (GFCI) protection must be provided for all 125-volt, single-phase, 15- and 20-ampere receptacle outlets that are not part of the permanent wiring of the building or structure when used for construction activities, in outdoor locations, in bathrooms, kitchens, and other wet or damp locations. All GFCI devices must be tested monthly by operating the test button and verifying that the device trips properly. Defective GFCIs must be replaced immediately.",
        ],
    },
    {
        "title": "Fire Prevention and Protection",
        "paragraphs": [
            "The facility fire prevention plan must be maintained in writing and available for employee review. The plan must include a list of all major fire hazards, proper handling and storage procedures for hazardous materials, potential ignition sources and their control, the type of fire protection equipment necessary to control each major hazard, procedures to control accumulations of flammable and combustible waste materials, and procedures for regular maintenance of safeguards installed on heat-producing equipment.",
            "Fire extinguisher requirements are determined by the occupancy class and the area of coverage required. Class A extinguishers with a minimum rating of 2-A must be distributed so that the travel distance to any extinguisher does not exceed 75 feet. Class B extinguishers must be distributed based on the hazard level: for ordinary hazards, the maximum travel distance is 50 feet. Fire extinguishers must be inspected monthly by visual examination and must receive a full maintenance inspection annually by a certified fire protection contractor.",
            "Automatic sprinkler systems must be designed, installed, and maintained in accordance with NFPA 13 (Standard for the Installation of Sprinkler Systems). The main drain test must be performed quarterly, and full flow testing must be conducted annually. Sprinkler heads must be inspected annually for signs of corrosion, damage, loading, or paint. Spare sprinkler heads must be maintained on-site in a cabinet with a wrench, with a minimum of six heads for systems with fewer than 300 heads.",
            "Hot work operations including welding, cutting, brazing, soldering, and grinding that produce sparks or open flames must be conducted under a hot work permit system. Before issuing a hot work permit, the area must be inspected to ensure that combustible materials are removed or protected, floors are swept clean of combustible debris, and flammable liquids and gases are removed from the area. A fire watch must be maintained for a minimum of 30 minutes after completion of hot work operations.",
            "Emergency evacuation drills must be conducted at least annually for all shifts. Drill records must document the date and time, employees participating, time for complete evacuation, any problems encountered, and corrective actions taken. Assembly points must be designated at a minimum distance of 100 feet from the building and must not obstruct emergency vehicle access routes. A personnel accountability system must be in place to verify that all employees have evacuated.",
        ],
    },
    {
        "title": "Machine Guarding Requirements",
        "paragraphs": [
            "All machines with moving parts that present a hazard of contact must be safeguarded in accordance with OSHA 29 CFR 1910.212 (General Requirements for All Machines). The guarding method must prevent the operator or other employees from having any part of their body in the danger zone during the operating cycle. Types of hazardous mechanical motions and actions include rotating motion, reciprocating motion, transverse motion, cutting action, punching action, shearing action, and bending action.",
            "Point of operation guards must be designed and constructed to prevent entry of hands, fingers, or other body parts into the point of operation. Fixed guards are preferred as they provide the highest level of protection. Where fixed guards are not feasible due to operational requirements, interlocked guards that prevent machine operation when the guard is open, or presence-sensing devices such as light curtains or safety mats, must be used. All guard designs must conform to the applicable ANSI/NFPA standards.",
            "Power transmission apparatus including flywheels, pulleys, belts, connecting rods, couplings, cams, spindles, chains, cranks, and gears must be guarded if they are within seven feet of the floor or working platform. Pulleys and belts must be fully enclosed or provided with rim guards. Sprockets and chains must be enclosed. All rotating shaft ends projecting more than one-half their diameter must be guarded by non-rotating caps or safety sleeves.",
            "Abrasive wheel machinery must have safety guards covering the spindle end, nut, and flange projections. The maximum exposure angle for grinding wheels must not exceed 90 degrees for bench and stand-mounted grinders and 180 degrees for cylindrical grinders. All grinding wheels must be ring-tested before mounting to detect cracks, and wheel speed must not exceed the manufacturer's rated maximum RPM. Tool rests must be adjusted to within 1/8 inch of the wheel and tongue guards to within 1/4 inch.",
            "Periodic inspection of all machine guards must be performed at least monthly. Inspections must verify that guards are securely attached, that no bypass mechanisms have been installed, that interlocking devices function properly, and that presence-sensing devices are calibrated according to manufacturer specifications. Defective guards must be reported immediately and machines must not be operated until repairs are completed. Inspection records must be maintained for a minimum of three years.",
        ],
    },
    {
        "title": "Respiratory Protection Program",
        "paragraphs": [
            "A written respiratory protection program must be established and maintained in accordance with OSHA 29 CFR 1910.134 whenever respirators are necessary to protect the health of employees. The program must include procedures for selecting respirators, medical evaluations, fit testing, proper use, maintenance, and storage. A program administrator must be designated who is qualified by appropriate training or experience to administer the program and conduct required evaluations.",
            "Medical evaluation must be completed before an employee is fit tested or required to use a respirator. The medical evaluation must be performed by a physician or other licensed health care professional (PLHCP) using the OSHA medical questionnaire or an examination that obtains the same information. Additional medical examinations may be required based on the questionnaire responses, the type of respirator to be used, and the conditions of use.",
            "Fit testing must be performed before initial use of a tight-fitting facepiece respirator, whenever a different size or model is used, whenever the employee reports or the employer observes changes in the employee's physical condition that could affect respirator fit, and at least annually thereafter. Qualitative fit test (QLFT) may be used for half-mask respirators only. Quantitative fit test (QNFT) must be used for full-facepiece respirators and must achieve a minimum fit factor of 500.",
            "Self-contained breathing apparatus (SCBA) must be provided for employees entering immediately dangerous to life or health (IDLH) atmospheres. SCBA units must have a minimum service life of 30 minutes. Units must be inspected monthly when not in use and after each use. Air cylinders must be hydrostatically tested at the intervals specified by the Department of Transportation: every 3 years for composite cylinders and every 5 years for steel and aluminum cylinders.",
            "Breathing air quality must meet the requirements of ANSI/CGA G-7.1 Grade D or higher. Compressed breathing air must contain 19.5% to 23.5% oxygen, no more than 5 mg/m³ condensed hydrocarbon, no more than 10 ppm carbon monoxide, no more than 1,000 ppm carbon dioxide, and must have no detectable odor. Air quality must be tested at least quarterly for supplied-air systems, and compressors must be equipped with carbon monoxide alarms set to activate at 10 ppm.",
        ],
    },
    {
        "title": "Scaffolding Safety Requirements",
        "paragraphs": [
            "All scaffolds must be designed by a qualified person and erected, moved, dismantled, or altered under the supervision of a competent person. The scaffold must be capable of supporting at least four times the maximum intended load without failure. The foundation must be firm, and base plates or mud sills must be used on all scaffolds. Scaffold components from different manufacturers must not be intermixed unless they are compatible and the scaffold's structural integrity is maintained.",
            "Guardrails must be installed along all open sides and ends of scaffold platforms that are more than 10 feet above a lower level. The top rail must be between 38 and 45 inches above the platform surface. Mid-rails must be installed approximately midway between the top rail and the platform surface. Toeboards with a minimum height of 3.5 inches must be installed along the edges of all scaffold platforms where persons are required to work or pass beneath the scaffold.",
            "Access to scaffold platforms must be provided by ladders, stair towers, ramps, walkways, or equivalent safe means of access. Cross braces must not be used as a means of access. Portable ladders used for scaffold access must extend at least 3 feet above the platform level and must be secured to prevent displacement. Stair towers must have uniform riser heights and tread depths throughout each flight of stairs.",
            "Scaffold platforms must be at least 18 inches wide, fully planked or decked between the front uprights and the guardrail supports. Gaps of more than 1 inch between adjacent planks or between planks and uprights are prohibited except where the employer can demonstrate that a wider gap is necessary and fall protection is provided. Scaffold planks must extend over their end supports by not less than 6 inches and not more than 12 inches, or they must be restrained from movement.",
            "Scaffolds must be inspected by a competent person before each work shift and after any occurrence that could affect the scaffold's structural integrity. Inspections must include checking the foundation, connections between components, bracing, platform condition, guardrails, and access components. Scaffolds that are found to be damaged or weakened must be immediately tagged out of service and must not be used until repaired by a qualified person.",
        ],
    },
    {
        "title": "Crane and Hoist Safety",
        "paragraphs": [
            "All crane and hoist operations must comply with OSHA 29 CFR 1910.179 (Overhead and Gantry Cranes) and 29 CFR 1926.1400 series (Cranes and Derricks in Construction). Crane operators must be certified by an accredited certification body or qualified through the employer's own program. Certification must specify the type and capacity of crane the operator is qualified to operate. Operators must demonstrate proficiency through written and practical examinations.",
            "A pre-operation inspection must be performed by the crane operator at the beginning of each shift. The inspection must include visual examination of all control mechanisms, safety devices, hooks, ropes, chains, and slings for damage or defects. Wire ropes must be inspected for broken wires, kinking, crushing, bird-caging, corrosion, and other damage. Hooks must be inspected for deformation, cracks, and wear. Any deficiencies must be corrected before the crane is used.",
            "Load charts must be readily available in the operator's cab at all times. The operator must verify the crane's rated capacity for the configuration being used and must not exceed the rated load. When operating near the maximum rated load, a designated signal person must assist with the lift. Critical lifts, defined as lifts exceeding 75% of the crane's rated capacity or lifts over occupied areas, require a written lift plan reviewed and approved by a qualified engineer.",
            "Riggers must be qualified through training and experience in rigging practices and procedures. All slings must be inspected before each use and must be removed from service if defective. Wire rope slings must not be used if they have broken wires, severe corrosion, kinking, or crushing. Synthetic web slings must not be used if they have acid or caustic burns, melting or charring, snags, tears, or broken stitching. The sling's rated capacity must be clearly marked and must not be exceeded.",
            "Power line clearance requirements must be observed for all crane operations. For lines rated 50 kV or less, a minimum clearance distance of 10 feet must be maintained between any part of the crane and the power line. For lines rated over 50 kV, the clearance must be increased by 4 inches for every 10 kV above 50 kV, or the minimum clearance specified in Table A of OSHA 1926.1408 must be used. A dedicated spotter must be assigned whenever work is performed near power lines.",
        ],
    },
]


def generate_large_html() -> None:
    """Generate a large HTML document by repeating safety sections with variation."""
    html_parts = [
        '<!DOCTYPE html>\n<html lang="en">\n<head>\n',
        '    <meta charset="UTF-8">\n',
        '    <title>Comprehensive Industrial Safety Manual — Federal 2023</title>\n',
        '</head>\n<body>\n',
        '<h1>Comprehensive Industrial Safety Manual — Federal 2023</h1>\n\n',
        '<p>This manual provides exhaustive safety requirements for industrial operations ',
        'across all sectors. Last updated June 2023. This document covers chemical handling, ',
        'confined space entry, electrical safety, fire prevention, machine guarding, ',
        'respiratory protection, scaffolding, and crane operations.</p>\n\n',
    ]

    total_chars = sum(len(p) for p in html_parts)
    chapter = 1

    while total_chars < TARGET_CHARS:
        for section in SECTIONS:
            if total_chars >= TARGET_CHARS:
                break

            section_html = f'<h2>Chapter {chapter}: {section["title"]}</h2>\n'

            for i, para in enumerate(section["paragraphs"]):
                # Add variation by prepending subsection reference
                varied = (
                    f'<h3>{chapter}.{i+1} Subsection — '
                    f'{section["title"]} (Revision {chapter})</h3>\n'
                    f'<p>{para}</p>\n'
                    f'<p>As referenced in Section {chapter}.{i+1} of this manual, '
                    f'compliance with these requirements is mandatory for all personnel '
                    f'operating under Federal jurisdiction. Failure to comply may result in '
                    f'citations under the applicable OSHA standards. Facilities must maintain '
                    f'documentation demonstrating compliance for a minimum retention period of '
                    f'five years from the date of the most recent audit or inspection. '
                    f'Additional guidance is available in Appendix {chr(65 + (i % 26))}-{chapter} '
                    f'of this manual.</p>\n\n'
                )
                section_html += varied

            html_parts.append(section_html)
            total_chars += len(section_html)
            chapter += 1

    html_parts.append('</body>\n</html>\n')

    output_text = "".join(html_parts)
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(output_text, encoding="utf-8")

    size_mb = len(output_text) / (1024 * 1024)
    print(f"✅ Generated: {OUTPUT_FILE.name}")
    print(f"   Size: {len(output_text):,} characters ({size_mb:.1f} MB)")
    print(f"   Chapters: {chapter - 1}")


def update_metadata() -> None:
    """Add the large document to the metadata.json file."""
    with open(METADATA_FILE) as f:
        records = json.load(f)

    new_entry = {
        "PartitionKey": "documents",
        "RowKey": "large_industrial_safety_manual.html",
        "Area": "Safety",
        "Type": "Manual",
        "DateModified": "2023-06-01T00:00:00Z",
        "Jurisdiction": "Federal",
    }

    # Avoid duplicates
    existing_keys = {r["RowKey"] for r in records}
    if new_entry["RowKey"] not in existing_keys:
        records.append(new_entry)
        with open(METADATA_FILE, "w") as f:
            json.dump(records, f, indent=4)
        print(f"✅ Added metadata entry for {new_entry['RowKey']}")
    else:
        print(f"   Metadata entry already exists for {new_entry['RowKey']}")


if __name__ == "__main__":
    generate_large_html()
    update_metadata()
