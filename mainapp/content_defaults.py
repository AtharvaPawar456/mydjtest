"""
Default FAQ and viva questions used when a project has none of its own
(Task 22, PD-08 / CT-03). Starter content is filled in by the content work;
the interface below is fixed so detail pages can rely on it.

    default_faq(product, site_settings) -> [{'q','a'}]
    default_viva(product)               -> [{'q','a'}]
"""
from __future__ import annotations


def default_faq(product, site_settings=None) -> list[dict]:
    delivery = getattr(site_settings, "delivery_time", "5–7 working days")
    support = getattr(site_settings, "support_days", 30)
    return [
        {"q": "Can you customise this project for my college?",
         "a": "Yes. Message us on WhatsApp with the changes you need (extra sensor, different display, app, report format) and we'll confirm what's possible before you decide."},
        {"q": "How long does it take?",
         "a": f"Kits and custom work are usually ready in {delivery}. Guides are available straight away."},
        {"q": "Do you help after delivery?",
         "a": f"Yes — {support} days of WhatsApp support for doubts while you build, test and present."},
        {"q": "Will you help with the report and viva?",
         "a": "We explain how the project works so you can write your report and answer viva questions yourself. Report and PPT templates are free on the site."},
        {"q": "Can I get a refund?",
         "a": "No — we don't offer refunds once work has started or a kit has been dispatched. Please ask every question before you confirm."},
    ]


# ---------------------------------------------------------------- viva (CT-03)
# Answers are short *guidance* on how to answer — never project-specific facts,
# so they stay true for every project they are shown on.

def _qa(q, a):
    return {"q": q, "a": a}


VIVA_OPEN = [
    _qa("What is the objective of your project?",
        "State the problem in one sentence, who faces it, and 2–3 measurable objectives (for example, "
        "\"send an alert within 10 seconds\"). Keep it short and in your own words."),
    _qa("Explain the block diagram of your project.",
        "Go block by block from input to processing to output. For each block say what it does and what "
        "signal, data or power passes to the next block. Practise drawing it on the board."),
]

VIVA_CLOSE = [
    _qa("Why did you choose these components (or tools) over the alternatives?",
        "For each main part, compare it with one alternative on cost, availability, accuracy, power and ease "
        "of use, and say why your choice fits this project."),
    _qa("What problems did you face and how did you solve them?",
        "Pick one or two real problems from your build — a noisy reading, a library error, a misaligned part — "
        "and explain how you found the cause and fixed it."),
    _qa("What are the limitations of your project?",
        "Be honest: range, accuracy, power use, cost, dataset size or the fact that it is a prototype. "
        "Knowing your limitations shows you understand the system."),
    _qa("What is the future scope?",
        "Give 2–3 realistic next steps, such as a better sensor, a mobile app, solar power, a larger dataset, "
        "field testing or a lower-cost design."),
]

# School models (science / craft): simpler wording, no block diagrams.
VIVA_OPEN_SCHOOL = [
    _qa("What is the aim of your model?",
        "Say in one or two sentences what your model shows or does, and why you chose it."),
    _qa("How does your model work?",
        "Explain it step by step, pointing to each part of the model as you speak."),
]

VIVA_CLOSE_SCHOOL = [
    _qa("Which materials did you use, and why?",
        "Name the main materials and say why each was right — easy to find, safe, cheap or reusable."),
    _qa("What problems did you face while making it?",
        "Describe one real difficulty and how you solved it. It shows the work is your own."),
    _qa("What did you learn from this project?",
        "Mention one science idea you now understand better and one practical skill you picked up."),
    _qa("How could you improve your model?",
        "Suggest one or two realistic improvements, such as better materials, taking measurements or adding a sensor."),
]

VIVA_POOLS = {
    "ml-ai": [
        _qa("Which dataset did you use, and how did you split it?",
            "Name the source, size and classes, the cleaning you did, and the train/test (or train/validation/test) "
            "split. Explain why the model must be tested on data it has never seen."),
        _qa("Why did you choose this model or algorithm?",
            "Compare it with one simpler option. Mention the type of data (images, text, numbers), the amount of "
            "data you had, and accuracy versus speed."),
        _qa("How did you measure the model's performance?",
            "Quote the metrics you actually measured — accuracy, precision, recall, F1, a confusion matrix — and "
            "explain why accuracy alone can mislead when classes are imbalanced."),
        _qa("What is overfitting, and how did you check for it?",
            "Overfitting is when a model memorises training data and does worse on new data. Compare training and "
            "test results; mention fixes like more data, augmentation, regularisation or early stopping."),
    ],
    "esp32": [
        _qa("Why did you use an ESP32?",
            "It has built-in Wi-Fi and Bluetooth, a faster processor and more memory than an Arduino Uno, and a "
            "12-bit ADC. Mention that its pins use 3.3 V logic, so 5 V signals need level shifting."),
        _qa("How does your device send data to the internet?",
            "Name the method you used (HTTP/REST, MQTT, or a platform such as Blynk or Firebase), where the data "
            "goes, how often it is sent and what happens when Wi-Fi drops."),
    ],
    "iot": [
        _qa("What is MQTT, and how is it different from HTTP?",
            "MQTT is a lightweight publish/subscribe protocol: devices publish to topics on a broker and "
            "subscribers receive them. HTTP is request/response. MQTT suits small, frequent messages."),
        _qa("How is your IoT system kept secure?",
            "Mention passwords or tokens not shared publicly, authentication on the dashboard or app, encrypted "
            "connections (HTTPS/TLS) where used, and what a real deployment would still need."),
    ],
    "raspberry-pi": [
        _qa("Why a Raspberry Pi instead of a microcontroller?",
            "A Pi is a small Linux computer — good for cameras, Python libraries and servers. Note its trade-offs: "
            "no built-in analog input, longer boot time and the need for a clean shutdown."),
    ],
    "arduino": [
        _qa("Which Arduino board did you use, and why is it enough?",
            "State the board and its key specs (an Uno is ATmega328P, 16 MHz, 5 V logic, 14 digital and 6 analog "
            "pins) and match them to the inputs and outputs your project needs."),
        _qa("What is the difference between digitalRead() and analogRead()?",
            "digitalRead gives HIGH or LOW. analogRead uses the ADC to return a number (0–1023 on a 10-bit Uno) "
            "proportional to the input voltage. Say which sensors use which."),
        _qa("What do setup() and loop() do?",
            "setup() runs once at power-on to set pin modes and start serial or libraries; loop() then runs "
            "repeatedly. Walk through what your loop() does each time."),
    ],
    "solar": [
        _qa("How does a solar panel produce electricity?",
            "By the photovoltaic effect: light frees electrons in the silicon cells, producing a DC voltage and "
            "current. Output depends on sunlight, angle and temperature."),
        _qa("How did you size the panel and the battery?",
            "Show the calculation: daily load in watt-hours, available sun hours, panel watts with a margin, and "
            "battery capacity allowing for safe depth of discharge."),
        _qa("What is MPPT, and does your system need it?",
            "Maximum Power Point Tracking keeps the panel at the voltage where it gives the most power. Compare it "
            "with simpler PWM charging and explain which one your project uses."),
        _qa("What protects the battery in your system?",
            "Explain the charge controller or BMS: over-charge and over-discharge cut-off, current limits and any "
            "fuse. Say what would happen without it."),
    ],
    "robotics": [
        _qa("How do you control the motors' speed and direction?",
            "A motor driver (an H-bridge such as L298N) reverses direction; PWM on its enable pin sets speed. "
            "Explain why the microcontroller cannot drive the motor directly."),
        _qa("How does the robot sense its surroundings?",
            "Explain each sensor. For an ultrasonic sensor: distance = speed of sound × echo time ÷ 2. Mention "
            "range, blind spots and how you handled false readings."),
    ],
    "software": [
        _qa("Explain the architecture of your application.",
            "Draw the layers: user interface, backend logic, database and any external APIs. Explain how one "
            "request flows through them."),
        _qa("Which database did you use, and why?",
            "Describe the main tables or collections and their relationships, and why a relational or NoSQL "
            "database suits your data."),
        _qa("How did you test your application?",
            "Mention the test cases you wrote or ran, the inputs you tried (including wrong ones), and the bugs "
            "the tests found."),
        _qa("How do you protect user data?",
            "Cover authentication, hashed passwords, input validation and access control, and what you would add "
            "before real users rely on it."),
    ],
    "simulation": [
        _qa("Why did you choose simulation for this project?",
            "Explain what simulation lets you test safely or cheaply (high power, many cases, expensive parts) "
            "and what it cannot show compared with hardware."),
        _qa("How did you validate your simulation model?",
            "Compare results with theory, datasheets or published results. State your assumptions, key parameters "
            "and solver settings."),
    ],
    "mechanical": [
        _qa("Which mechanism does your project use, and why?",
            "Name it (gears, linkage, cam, hydraulic or pneumatic cylinder, belt, screw) and explain how it "
            "converts input motion or force into the output you need."),
        _qa("How did you select the materials?",
            "Compare strength, weight, cost, availability and ease of machining or welding. Say where you used "
            "each material and why."),
        _qa("What design calculations did you do?",
            "Show the main ones with your numbers: force or torque required, power, stress in critical parts and "
            "the factor of safety you chose."),
        _qa("How did you choose the motor or actuator?",
            "Work out the torque and speed the load needs; power = torque × angular speed. Add a margin for "
            "friction and losses."),
    ],
    "electrical": [
        _qa("How is your circuit protected?",
            "Explain fuses or MCBs, isolation between high and low voltage, component ratings and earthing. "
            "Safety questions are common for anything connected to the mains."),
        _qa("How did you measure voltage and current?",
            "Name the sensing method (voltage divider or transformer, current sensor or CT), how the signal reaches "
            "the controller, and how you checked accuracy against a meter."),
        _qa("What is the difference between real, reactive and apparent power?",
            "Real power P (W) does useful work, reactive power Q (VAR) moves back and forth in inductors and "
            "capacitors, apparent power S (VA) combines them. Power factor = P ÷ S."),
    ],
    "hardware": [
        _qa("How does your main sensor work, and how did you calibrate it?",
            "Explain the physical principle, the output type (digital, analog or I2C/UART), and how you checked "
            "its readings against a known reference."),
        _qa("How is your circuit powered?",
            "Give the supply voltage, any regulator, the total current your parts draw, and why motors or relays "
            "need a separate supply or driver."),
    ],
    "science": [
        _qa("What scientific principle does your model show?",
            "Name the principle and explain it simply, using your model as the example. Link it to the chapter "
            "in your textbook."),
        _qa("What did you observe, and what does it show?",
            "Describe what happened step by step, any readings you took, and what the result tells us."),
        _qa("How did you make your experiment fair?",
            "Say what you changed, what you measured and what you kept the same (control variables), and why "
            "repeating the test helps."),
        _qa("Where is this idea used in real life?",
            "Give one or two everyday or industry examples of the same principle."),
    ],
}

_TECH_ORDER = ["ml-ai", "esp32", "iot", "raspberry-pi", "arduino", "solar", "robotics"]


def _viva_pools(product) -> list[str]:
    from .menu_card import build_type, technologies

    cat = getattr(product, "category_slug", "") or ""
    techs = set(technologies(product))
    btype = build_type(product)
    pools = [t for t in _TECH_ORDER if t in techs]
    if cat in ("science", "craft"):
        pools.insert(0, "science")
    if cat == "mechanical":
        pools.insert(0, "mechanical")
    if cat == "electrical" and "solar" not in pools:
        pools.append("electrical")
    if btype == "simulation" or "matlab" in techs:
        pools.append("simulation")
    if btype in ("software", "hybrid") or techs & {"python", "web-app"}:
        pools.append("software")
    if btype in ("hardware", "hybrid") and cat not in ("mechanical", "science", "craft"):
        pools.append("hardware")
    return list(dict.fromkeys(pools)) or ["hardware"]


def default_viva(product, limit: int = 4) -> list[dict]:
    """8–10 generic viva questions with short answer guidance, tailored by technology."""
    if product is None:
        return VIVA_OPEN + VIVA_CLOSE
    keys = _viva_pools(product)
    school = getattr(product, "category_slug", "") in ("science", "craft")
    pools = [VIVA_POOLS[k] for k in keys]
    picked, depth = [], 0
    while len(picked) < limit and any(depth < len(p) for p in pools):
        for pool in pools:
            if depth < len(pool) and len(picked) < limit:
                picked.append(pool[depth])
        depth += 1
    if len(picked) < 2:  # always at least two technology questions
        picked += [q for q in VIVA_POOLS["hardware"] if q not in picked][: 2 - len(picked)]
    if school:
        return VIVA_OPEN_SCHOOL + picked + VIVA_CLOSE_SCHOOL
    return VIVA_OPEN + picked + VIVA_CLOSE
