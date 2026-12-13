"""
Starter written content for the audience pages (Task 22, AU-01..AU-06).

Plain data, edited here (no DB): branch intros + FAQs, school grade-band
curriculum notes, the science-exhibition checklist and the teacher package
tiers. Rules: accurate, general enough to stay correct, no invented claims,
no prices, no counts.
"""

# ------------------------------------------------------------------ AU-01 branches
# intro: 150–250 words. faqs: (question, answer).
BRANCH_CONTENT = {
    "computer-it": {
        "intro": (
            "Computer Engineering and IT projects are judged on two things: does the software solve a real "
            "problem, and can you explain how every part of it works. Good final-year topics usually combine a "
            "clean web or mobile front end with a back end, a database and one stronger idea such as "
            "recommendation, automation, security or data analysis. Mini projects can be smaller — a well-built "
            "CRUD app with login, search and reports is enough to show you understand the full stack.\n\n"
            "When you choose, check three things. First, scope: pick something you can finish, test and demo in "
            "the time you have, then add features. Second, data: decide early where your data comes from and how "
            "it is stored. Third, documentation: keep your architecture diagram, database design (ER diagram), "
            "use-case diagrams and test cases up to date as you build, because these are what examiners ask for "
            "in the report and the viva.\n\n"
            "The guides below include source code structure, setup steps and the reasoning behind each module, "
            "so you can build the project yourself, change it to suit your college's requirements and answer "
            "questions about it with confidence."
        ),
        "faqs": [
            ("Which language or framework should I use?",
             "Use what your team already knows best. Python with Django or Flask, Java, and JavaScript stacks are "
             "all widely accepted; examiners care more about a working, well-explained project than the framework."),
            ("Is a pure software project acceptable for a final-year submission?",
             "In most Computer and IT departments, yes. Check your college's guidelines, and make sure the project "
             "has a clear problem statement, a database design and proper testing."),
            ("What diagrams are usually needed in the report?",
             "Commonly a system architecture or block diagram, an ER diagram, use-case and data-flow diagrams, and "
             "screenshots with test cases. Your guide or department template is the final word."),
        ],
    },
    "ai-ds": {
        "intro": (
            "AI and Data Science projects stand out when they start from a clear question and an honest "
            "dataset, not from a model name. A strong project explains where the data comes from, how it was "
            "cleaned, which features matter, which models were compared and how the result was measured — "
            "accuracy alone is rarely enough, so include precision, recall or error metrics that suit the "
            "problem.\n\n"
            "For a mini project, a well-documented classification, regression or clustering study on a public "
            "dataset is a good scope. For a final-year project, add something that makes the work usable: a "
            "small web app or dashboard, a computer-vision pipeline running on a camera, or a chatbot that "
            "answers from your own documents. Keep a notebook that records every experiment so you can show how "
            "you reached the final model.\n\n"
            "Before you start, check the compute you need. Many vision and language projects run fine on a laptop "
            "or a free cloud notebook if you pick a suitable pre-trained model and fine-tune it, instead of "
            "training from scratch. The guides below list the libraries, datasets and steps so you can reproduce "
            "the results and then improve them with your own ideas."
        ),
        "faqs": [
            ("Do I need a GPU for an AI project?",
             "Not always. Classical machine learning runs on any laptop, and many deep-learning projects can use "
             "pre-trained models or a free cloud notebook for training."),
            ("Where can I get a dataset?",
             "Public sources such as Kaggle, the UCI Machine Learning Repository and government open-data portals "
             "are common choices. Always cite the source in your report."),
            ("How do I show my model is good?",
             "Split your data into training and test sets, compare at least two approaches, and report metrics that "
             "fit the problem (for example precision and recall for imbalanced classes) with a confusion matrix."),
        ],
    },
    "extc-ece": {
        "intro": (
            "Electronics and Telecommunication (EXTC / ECE) projects are strongest when hardware, firmware and "
            "communication come together. Typical topics use a microcontroller such as Arduino or ESP32, a few "
            "sensors, and a way to send the data — Wi-Fi, Bluetooth, LoRa or GSM — to a phone, dashboard or "
            "cloud service. Signal-processing and embedded-control projects are also a good fit for this "
            "branch.\n\n"
            "For a mini project, aim for one sensor-to-output chain that works reliably, such as a monitoring "
            "system with alerts. For a final-year project, add a clear engineering challenge: low power "
            "operation, a wireless link with range testing, a custom PCB, or data logging with analysis. "
            "Examiners usually ask about the block diagram, the circuit, why you chose each component and how "
            "the communication protocol works, so keep those explanations ready.\n\n"
            "Plan your component list early and test each module on its own before you connect everything. "
            "The guides below include the block diagram, wiring, code and component details, so you can build "
            "the project step by step and understand each stage of the signal path."
        ),
        "faqs": [
            ("Arduino or ESP32 — which should I use?",
             "Arduino Uno is simpler for basic sensing and control. ESP32 adds built-in Wi-Fi and Bluetooth and "
             "more processing power, so it suits IoT and wireless projects."),
            ("Do I need to design my own PCB?",
             "It is not required for most submissions, but a simple custom PCB (for example in KiCad) makes the "
             "build neater and is a good talking point in the viva."),
            ("What will examiners ask about?",
             "Usually the block diagram, why each component was chosen, how the sensors and communication "
             "protocol work, and what you measured while testing."),
        ],
    },
    "electrical": {
        "intro": (
            "Electrical Engineering projects usually deal with generating, converting, controlling or "
            "protecting electrical power. Popular areas include solar and renewable energy, battery charging "
            "and monitoring, motor control, power-quality and energy metering, protection systems and smart "
            "home or industrial automation. Simulation projects in MATLAB/Simulink are also widely accepted "
            "when a full hardware build is not practical.\n\n"
            "Safety comes first. Work at low voltage wherever you can, use proper isolation, fuses and "
            "enclosures, and never test mains-voltage circuits without supervision. A well-made low-voltage "
            "prototype with clear measurements is better than a risky high-power build.\n\n"
            "For a mini project, choose one measurable function — for example a voltage and current monitor "
            "or a speed controller for a small DC motor. For a final-year project, combine a power stage with "
            "control and monitoring, and present readings such as efficiency, response time or energy saved. "
            "Examiners will ask about your circuit, the ratings you chose and how the system stays safe. The "
            "guides below show the circuit, components and calculations so you can build and explain each part."
        ),
        "faqs": [
            ("Can I submit a simulation-only project?",
             "Many colleges accept MATLAB/Simulink projects, especially for power systems and drives. Confirm "
             "with your guide, and present clear results and graphs."),
            ("How do I keep a power project safe?",
             "Prefer low-voltage designs, use fuses, isolation and proper enclosures, and test any mains-connected "
             "part only under supervision."),
            ("What results should I show?",
             "Measured values such as voltage, current, power, efficiency or response time, compared with what "
             "you expected from your calculations."),
        ],
    },
    "mechanical": {
        "intro": (
            "Mechanical Engineering projects show how well you can design, make and test a working mechanism. "
            "Common themes include automation and material handling, renewable-energy devices, agricultural "
            "machines, vehicle systems, fixtures and simple robotics. Many projects now add a small "
            "microcontroller and sensors, which turns a purely mechanical model into a smarter, measurable "
            "system.\n\n"
            "Start with the design: a sketch, a CAD model and the basic calculations for loads, speeds, "
            "torque or power. Choose materials and standard parts you can actually buy and machine. For a "
            "mini project, a well-finished mechanism that demonstrates one principle is enough. For a "
            "final-year project, add testing — measure what the machine does and compare it with your "
            "design calculations.\n\n"
            "Keep a record of the fabrication steps with photos, because the report and the viva usually "
            "cover design choices, manufacturing processes and cost. The guides below list parts, steps and "
            "the working principle, so you can build the model yourself and explain why it was designed the "
            "way it is."
        ),
        "faqs": [
            ("Which CAD software should I use?",
             "Any software your college teaches is fine — SolidWorks, Fusion 360, CATIA or Creo. Include the "
             "drawings in your report."),
            ("Do I need calculations in the report?",
             "Yes. Basic design calculations for forces, torque, speed or power, and the reasons for your "
             "material choice, are expected in most mechanical projects."),
            ("Can I add electronics to a mechanical project?",
             "Yes. Sensors and a simple controller for automation or measurement are common and make testing "
             "easier to present."),
        ],
    },
    "instrumentation": {
        "intro": (
            "Instrumentation Engineering projects are about measuring something accurately and using that "
            "measurement to monitor or control a process. Good topics combine a sensor or transducer, signal "
            "conditioning, a controller and a display, logger or actuator — for example level, flow, "
            "temperature, pressure or gas monitoring, and closed-loop control using a PID algorithm.\n\n"
            "What makes an instrumentation project strong is how carefully you handle the measurement. "
            "Explain the sensing principle, calibrate the sensor against a known reference, and show the "
            "accuracy, range and response of your system. If you add control, record how the system responds "
            "to a change and how you tuned it.\n\n"
            "For a mini project, a calibrated measurement and display system is a good scope. For a "
            "final-year project, add control, data logging or remote monitoring, or interface with a PLC or "
            "SCADA-style dashboard if your lab supports it. The guides below explain the sensors, circuits "
            "and code so you can build each stage and talk confidently about calibration and control in your "
            "viva."
        ),
        "faqs": [
            ("How do I calibrate my sensor?",
             "Compare its readings with a trusted reference at several points across the range, then correct "
             "the offset and gain in your code. Record the before and after values."),
            ("Is PID control expected?",
             "Not always, but a simple closed-loop control with tuning results is a strong addition to a "
             "final-year instrumentation project."),
            ("Can I use Arduino instead of a PLC?",
             "Yes, for most college projects. If your lab has a PLC, using it for the control part is a good "
             "industry-relevant choice."),
        ],
    },
    "civil": {
        "intro": (
            "Civil Engineering projects often focus on structures, materials, water, transportation or the "
            "environment. Many final-year projects are experimental studies — for example testing concrete "
            "or other materials with different mix proportions — or design and analysis work carried out in "
            "software. Monitoring projects that use sensors to watch water levels, soil moisture, vibration "
            "or structural movement are a growing area and pair well with simple electronics.\n\n"
            "A good civil project has a clear objective, follows the relevant code or standard method for "
            "tests, and presents results with tables and graphs. If you build a working model — such as a "
            "rainwater-harvesting or smart-irrigation setup — explain the design calculations behind it and "
            "what the model demonstrates at full scale.\n\n"
            "For a mini project, a focused study or a demonstration model is enough. For a final-year "
            "project, add measurements, analysis and conclusions that answer your original question. The "
            "guides below show the setup, materials and steps so you can reproduce the work and explain the "
            "method in your report and viva."
        ),
        "faqs": [
            ("What kind of project suits Civil Engineering?",
             "Material testing studies, structural design and analysis, water and environmental projects, "
             "transportation studies and sensor-based monitoring models are all common."),
            ("Which software is useful?",
             "Tools such as AutoCAD, STAAD.Pro and ETABS are widely used for drawing and structural analysis; "
             "use what your department supports."),
            ("How should I present test results?",
             "Follow the standard test method, record readings in tables, plot the trends and compare them with "
             "the expected values or code limits."),
        ],
    },
    "automobile": {
        "intro": (
            "Automobile Engineering projects deal with how vehicles are powered, controlled and kept safe. "
            "Popular themes include electric-vehicle subsystems such as battery monitoring and motor control, "
            "driver-assistance and safety features (obstacle detection, drowsiness alerts, automatic braking "
            "demonstrators), vehicle diagnostics and telematics, and improvements to braking, suspension or "
            "fuel systems.\n\n"
            "Because full-size vehicle work is rarely practical in college, most projects build a scaled "
            "model or a test rig that demonstrates the principle. That is perfectly acceptable — explain what "
            "your model represents, the calculations behind it and how the idea would scale to a real "
            "vehicle.\n\n"
            "For a mini project, choose one subsystem and show it working. For a final-year project, add "
            "sensing, control and measured results, such as stopping distance on your rig, battery behaviour "
            "or detection range. Safety and reliability are common viva topics, so be ready to explain how "
            "your design fails safely. The guides below list components and steps so you can build the model "
            "and understand each part."
        ),
        "faqs": [
            ("Is a scaled model acceptable?",
             "Yes. Most automobile projects use a scaled model or test rig. Explain clearly what it represents "
             "and how it would apply to a real vehicle."),
            ("Are EV projects a good choice?",
             "Yes — battery monitoring, motor control and charging are relevant and can be built safely at low "
             "voltage."),
            ("What do examiners usually ask?",
             "The working principle, your design calculations, the components chosen and how the system behaves "
             "if something fails."),
        ],
    },
    "biomedical": {
        "intro": (
            "Biomedical Engineering projects apply electronics and computing to health and medicine. Common "
            "topics include measuring vital signs such as heart rate, SpO2, temperature and ECG, patient "
            "monitoring with alerts, assistive devices, rehabilitation aids, and medical image or signal "
            "analysis using machine learning.\n\n"
            "Remember that a student project is a prototype for learning, not a certified medical device. "
            "Use body-safe, battery-powered circuits with proper isolation, never connect anything to a "
            "person from mains power, and avoid testing on patients. Compare your readings with a commercial "
            "device to show how accurate your prototype is, and state its limits honestly in the report.\n\n"
            "For a mini project, a single-parameter monitor with a display or phone app is a good scope. For a "
            "final-year project, combine several measurements, add data logging or remote alerts, or analyse "
            "biomedical signals and images with suitable algorithms. The guides below explain the sensors, "
            "circuits and code so you can build the system step by step and discuss safety and accuracy with "
            "confidence."
        ),
        "faqs": [
            ("Can I test my device on people?",
             "Only on yourself or classmates with battery-powered, isolated circuits and your guide's approval. "
             "Never test on patients; a student prototype is not a medical device."),
            ("How do I show my readings are correct?",
             "Take readings alongside a commercial device (for example a pulse oximeter) and report the "
             "difference in a table."),
            ("Are image-analysis projects suitable?",
             "Yes. Public medical-image datasets are available for learning; cite the source and describe the "
             "limits of your model."),
        ],
    },
}

# ------------------------------------------------------------------ AU-02 school bands
CURRICULUM_NOTE = (
    "Chapter names and numbers differ between NCERT editions and state boards — match the theme with your "
    "current textbook."
)

SCHOOL_BAND_NOTES = {
    "class-1-4": {
        "summary": "Environmental Studies (EVS / The World Around Us): observe, sort and make simple things.",
        "themes": [
            ("EVS", "Plants and animals around us, food, water, shelter, family and community, travel and "
                    "transport, weather and seasons"),
            ("Activities", "Sorting materials, growing seeds, simple paper and clay models, sun and shadow"),
        ],
    },
    "class-5-7": {
        "summary": "Middle-school Science: materials, magnets, light, electricity and living things.",
        "themes": [
            ("Class 5 EVS", "Water, food and plants, animals and their senses, simple machines around the home"),
            ("Class 6 Science", "Materials and their properties, separation of substances, magnets, light and "
                                "shadows, measurement and motion, simple electric circuits"),
            ("Class 7 Science", "Heat and temperature, acids, bases and salts, nutrition and respiration, "
                                "electric current and its effects, light, water and air"),
        ],
    },
    "class-8-10": {
        "summary": "High-school Science: force, light, sound, electricity and magnetism, chemical reactions.",
        "themes": [
            ("Class 8 Science", "Force and pressure, friction, sound, light, chemical effects of electric "
                                "current, combustion, crop production, microorganisms"),
            ("Class 9 Science", "Motion, force and laws of motion, gravitation, work and energy, sound, "
                                "atoms and molecules, cells and tissues"),
            ("Class 10 Science", "Light – reflection and refraction, the human eye, electricity, magnetic "
                                 "effects of electric current, chemical reactions, metals and non-metals, "
                                 "life processes, our environment"),
        ],
    },
    "class-11-12": {
        "summary": "Senior Physics, Chemistry, Biology and Computer Science — investigatory projects.",
        "themes": [
            ("Physics", "Laws of motion, work–energy–power, thermodynamics, oscillations and waves, "
                        "electrostatics, current electricity, magnetism and electromagnetic induction, "
                        "alternating current, optics, semiconductor electronics"),
            ("Chemistry", "Chemical kinetics, electrochemistry, solutions, everyday organic chemistry"),
            ("Biology", "Plant physiology, human physiology, ecology and environment, biotechnology basics"),
            ("Computer Science", "Python programming, data handling, databases and SQL, computer networks"),
        ],
    },
}

# ------------------------------------------------------------------ AU-03 exhibition guide
EXHIBITION_STEPS = [
    {
        "title": "Pick a topic",
        "icon": "fa-solid fa-lightbulb",
        "points": [
            "Start from a chapter you enjoyed or a problem you see around you (water, waste, energy, safety).",
            "Check the exhibition theme and category rules from your school or the organiser.",
            "Choose a project you can build and explain yourself in the time you have.",
            "Write one question your model answers, e.g. “How does a hydraulic lift multiply force?”",
        ],
    },
    {
        "title": "Build",
        "icon": "fa-solid fa-screwdriver-wrench",
        "points": [
            "List materials first; prefer safe, low-voltage (battery) circuits.",
            "Make a rough version, test it, then build the neat final model.",
            "Keep notes and photos of each step — they become your chart and your story.",
            "Do a full test run at home and carry spare batteries, wires and glue on the day.",
        ],
    },
    {
        "title": "Make the chart",
        "icon": "fa-solid fa-file-lines",
        "points": [
            "Title, your name and class at the top, in large letters.",
            "Aim / question → materials → working principle (with a labelled diagram) → result.",
            "Add one real-life application and one thing you would improve.",
            "Keep text short; use diagrams, arrows and headings so judges can read it in a minute.",
        ],
    },
    {
        "title": "Explain to the judges",
        "icon": "fa-solid fa-comments",
        "points": [
            "Practise a 1-minute explanation: problem, how it works, what you found.",
            "Know the science behind it — judges often ask “why” and “what if”.",
            "Show the model working; if something fails, explain what should happen and why.",
            "Be honest about what you built yourself and what you learned.",
        ],
    },
]

# ------------------------------------------------------------------ AU-04 / AU-05 teachers
TEACHER_OFFERINGS = [
    {"key": "kits", "title": "Bulk kits for a class", "icon": "fa-solid fa-box-open",
     "desc": "One kit per team for a class activity or exhibition, with a step-by-step guide students can follow.",
     "wa_title": "Bulk project kits for a class"},
    {"key": "lab", "title": "Lab setup", "icon": "fa-solid fa-flask-vial",
     "desc": "Help planning a science, tinkering or electronics lab: equipment list, reusable kits and layout.",
     "wa_title": "School lab setup"},
    {"key": "workshop", "title": "Workshop booking", "icon": "fa-solid fa-chalkboard-user",
     "desc": "Hands-on 40–60 minute sessions for students on campus — pick from our workshop list.",
     "wa_title": "Workshop for our school", "url": "/workshops/?aud=school"},
    {"key": "training", "title": "Teacher training", "icon": "fa-solid fa-person-chalkboard",
     "desc": "Sessions for teachers on running project activities, simple electronics and coding with students.",
     "wa_title": "Teacher training"},
]

# Tiers describe scope only. No prices: every tier is "Request quote".
SCHOOL_PACKAGES = [
    {
        "key": "starter", "name": "Starter", "tagline": "One class, one activity",
        "rows": {
            "Students covered": "One class / section",
            "Kits": "One kit per team for one project",
            "Training": "One hands-on session for students",
            "Teacher support": "Short walkthrough for the class teacher",
        },
    },
    {
        "key": "standard", "name": "Standard", "tagline": "A grade or a term of activities", "highlight": True,
        "rows": {
            "Students covered": "Several sections of a grade",
            "Kits": "Team kits for two or more projects",
            "Training": "Sessions for each section",
            "Teacher support": "Teacher training session + activity plan",
        },
    },
    {
        "key": "lab", "name": "Lab", "tagline": "A tinkering / science lab",
        "rows": {
            "Students covered": "Whole school, through the lab",
            "Kits": "Reusable lab kit set + consumables list",
            "Training": "Lab setup help and student sessions",
            "Teacher support": "Teacher training days + project plan for the year",
        },
    },
]
