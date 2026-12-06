# Workshops — review sheet (Task 19)

All 28 workshops are short, single-topic, step-by-step sessions of 40–60 minutes. The first 20 sessions are free (community initiative).
Edit the wording in `project-ideas/workshop-ideas.json`, then run `python manage.py load_workshops --replace` (deletes any workshop that is no longer in the file).

| # | Workshop | For | Min | Steps |
|---|---|---|---|---|
| 1 | [How to Make Your First IoT Project](/workshops/how-to-make-your-first-iot-project/) | College | 60 | 6 |
| 2 | [Control an LED from Your Phone over Wi-Fi](/workshops/control-an-led-from-your-phone-over-wi-fi/) | College, School | 45 | 6 |
| 3 | [Send Sensor Data to a Free Cloud Dashboard](/workshops/send-sensor-data-to-a-free-cloud-dashboard/) | College | 60 | 6 |
| 4 | [Get Phone Alerts from Your Project (Telegram Bot)](/workshops/get-phone-alerts-from-your-project-telegram-bot/) | College | 45 | 6 |
| 5 | [Arduino in 45 Minutes: Blink, Button, Buzzer](/workshops/arduino-in-45-minutes-blink-button-buzzer/) | College, School | 45 | 5 |
| 6 | [Read Any Sensor: Temperature, Distance and Light](/workshops/read-any-sensor-temperature-distance-and-light/) | College, School | 50 | 5 |
| 7 | [Make a Local Server and Host Your Website on It](/workshops/make-a-local-server-and-host-your-website/) | College | 60 | 5 |
| 8 | [Put Your Project Online for Free](/workshops/put-your-project-online-for-free/) | College | 50 | 5 |
| 9 | [Git and GitHub in 45 Minutes](/workshops/git-and-github-in-45-minutes/) | College | 45 | 5 |
| 10 | [Build Your First REST API with Python](/workshops/build-your-first-rest-api-with-python/) | College | 60 | 6 |
| 11 | [Turn a Raspberry Pi into a Home Server](/workshops/turn-a-raspberry-pi-into-a-home-server/) | College | 60 | 6 |
| 12 | [Run an AI Model on Your Own Laptop (No Internet)](/workshops/run-an-ai-model-on-your-own-laptop-no-internet/) | College | 45 | 5 |
| 13 | [Build a Simple AI Agent in Python](/workshops/build-a-simple-ai-agent-in-python/) | College | 60 | 6 |
| 14 | [Chat with Your Own PDF Notes Using AI](/workshops/chat-with-your-own-pdf-notes-using-ai/) | College | 60 | 6 |
| 15 | [Prompt Writing Basics for Engineers](/workshops/prompt-writing-basics-for-engineers/) | College | 40 | 5 |
| 16 | [Detect Faces and Objects with Python](/workshops/detect-faces-and-objects-with-python/) | College | 60 | 6 |
| 17 | [Soldering Basics: Make a Blinking LED Board](/workshops/soldering-basics-make-a-blinking-led-board/) | College, School | 50 | 6 |
| 18 | [Use a Multimeter the Right Way](/workshops/use-a-multimeter-the-right-way/) | College | 40 | 5 |
| 19 | [Design Your First PCB in KiCad](/workshops/design-your-first-pcb-in-kicad/) | College | 60 | 6 |
| 20 | [Make a Motor Move: DC Motor + Driver](/workshops/make-a-motor-move-dc-motor-and-driver/) | College, School | 45 | 5 |
| 21 | [Control a Servo Motor (Robot Arm Basics)](/workshops/control-a-servo-motor-robot-arm-basics/) | College, School | 40 | 5 |
| 22 | [Line-Follower Robot: How the Sensor Works](/workshops/line-follower-robot-how-the-sensor-works/) | College | 60 | 6 |
| 23 | [Solar Panel Basics: Charge a Battery Safely](/workshops/solar-panel-basics-charge-a-battery-safely/) | College, School | 45 | 5 |
| 24 | [Electricity Basics: Build Simple Circuits](/workshops/electricity-basics-build-simple-circuits/) | School | 40 | 5 |
| 25 | [Breadboard Fun: LEDs, Switches and Buzzers](/workshops/breadboard-fun-leds-switches-and-buzzers/) | School | 40 | 5 |
| 26 | [Block Coding with Arduino](/workshops/block-coding-with-arduino/) | School | 45 | 5 |
| 27 | [How ChatGPT Works, Explained Simply and Safely](/workshops/how-chatgpt-works-explained-simply-and-safely/) | School | 40 | 5 |
| 28 | [Make a Working Model for the Science Exhibition](/workshops/make-a-working-model-for-the-science-exhibition/) | School | 60 | 6 |

## Details

### 1. How to Make Your First IoT Project — 60 min

*Build an ESP32 gadget that shows live temperature and humidity on your phone.*

IoT (Internet of Things) means everyday objects that send data over the internet. Students wire a DHT11 sensor to an ESP32, program it in Arduino IDE, and open a small web page on their phone that shows the readings. They leave with a working IoT project and the code to build on.

- **Step 1 — Understand IoT and the ESP32** (8 min): IoT in one line: sensor + board + Wi-Fi + screen; ESP32 DevKit pins: 3.3V, GND, GPIO
- **Step 2 — Set up Arduino IDE** (12 min): Add the ESP32 board package in Boards Manager; Select the board and COM port; Upload a test sketch
- **Step 3 — Wire the DHT11 sensor** (10 min): VCC to 3.3V, GND to GND, DATA to GPIO 4; Install the DHT sensor library
- **Step 4 — Read values in Serial Monitor** (10 min): Print temperature and humidity every 2 seconds; Fix 'nan' errors (loose wire or wrong pin)
- **Step 5 — Show readings on your phone** (15 min): Connect the ESP32 to Wi-Fi and note its IP address; Run a simple web server page; Open the IP in the phone browser
- **Step 6 — Wrap-up and next steps** (5 min): Recap: sensor → ESP32 → Wi-Fi → phone; Ideas: add an alert or a cloud dashboard next

- **Build:** ESP32 + DHT11 sensor node; A web page showing live readings on a phone
- **Kit per team:** 1 × ESP32 DevKit V1; 1 × DHT11 sensor module; 1 × breadboard; 3 × jumper wires; 1 × micro-USB data cable
- **Prerequisites:** No prior experience needed; Laptop with Arduino IDE 2 installed (one per team)
- [ ] Wording reviewed

### 2. Control an LED from Your Phone over Wi-Fi — 45 min

*Switch an LED on and off from your phone's browser using an ESP32.*

This is the first step of home automation. Students wire an LED to an ESP32, upload a small web server, and press ON/OFF buttons on their phone to control it. They leave knowing how a smart switch works.

- **Step 1 — Meet the ESP32 and the LED** (7 min): ESP32 = small computer with Wi-Fi; LED has + (long leg) and − (short leg); Why a 220 Ω resistor protects the LED
- **Step 2 — Upload the Blink sketch** (10 min): Select ESP32 board and COM port; Blink the LED on GPIO 26
- **Step 3 — Wire the LED on a breadboard** (6 min): GPIO 26 → resistor → LED + leg; LED − leg to GND
- **Step 4 — Add a Wi-Fi web server** (12 min): Enter Wi-Fi name and password in the code; Two links: /on and /off; Read the IP address in Serial Monitor
- **Step 5 — Test from your phone** (5 min): Open the IP address in the phone browser; Press ON and OFF and watch the LED
- **Step 6 — Wrap-up and next steps** (5 min): How a smart plug uses a relay instead of an LED; Safety: never touch 230 V mains wiring

- **Build:** An LED circuit on a breadboard; An ESP32 web page with ON/OFF buttons
- **Kit per team:** 1 × ESP32 DevKit V1; 1 × 5 mm LED; 1 × 220 Ω resistor; 1 × breadboard; 2 × jumper wires; 1 × micro-USB data cable
- **Prerequisites:** No prior experience needed; Laptop with Arduino IDE 2 installed (one per team)
- [ ] Wording reviewed

### 3. Send Sensor Data to a Free Cloud Dashboard — 60 min

*Send ESP32 sensor readings to ThingSpeak and watch live charts from anywhere.*

A cloud dashboard stores your sensor readings online and draws charts. Students connect an ESP32 with a DHT11 to Wi-Fi and send temperature and humidity to a free ThingSpeak channel. They leave with a live chart they can open on any phone, from anywhere.

- **Step 1 — Create a ThingSpeak channel** (10 min): Sign up and create a new channel; Add Field 1 (temperature) and Field 2 (humidity); Copy the Write API Key
- **Step 2 — Wire and read the DHT11** (12 min): DATA to GPIO 4, power from 3.3V; Check readings in Serial Monitor
- **Step 3 — Add Wi-Fi and the ThingSpeak library** (10 min): Install the ThingSpeak library in Arduino IDE; Put Wi-Fi details, channel ID and API key in the code
- **Step 4 — Send data every 20 seconds** (13 min): Use writeFields() to send both values; Free plan needs at least 15 seconds between updates; Check the HTTP 200 reply in Serial Monitor
- **Step 5 — View charts on your phone** (10 min): Open the channel's public view link; Add a gauge widget
- **Step 6 — Wrap-up and next steps** (5 min): Recap: device → Wi-Fi → cloud → chart; Next: add alerts or more sensors

- **Build:** ESP32 + DHT11 node that uploads to the cloud; A ThingSpeak channel with live charts
- **Kit per team:** 1 × ESP32 DevKit V1; 1 × DHT11 sensor module; 1 × breadboard; 3 × jumper wires; 1 × micro-USB data cable
- **Prerequisites:** Laptop with Arduino IDE 2 installed (one per team); A free ThingSpeak (MathWorks) account; Basic idea of uploading code to a board helps
- [ ] Wording reviewed

### 4. Get Phone Alerts from Your Project (Telegram Bot) — 45 min

*Make an ESP32 send a Telegram message to your phone when motion is detected.*

Many projects need to warn you when something happens. Students create a Telegram bot with BotFather, wire a PIR motion sensor to an ESP32, and get a phone alert whenever someone walks past. They leave with a reusable alert code for any project.

- **Step 1 — Create a bot with BotFather** (10 min): Send /newbot to @BotFather and copy the token; Get your chat ID from @userinfobot; Keep the token secret
- **Step 2 — Install the libraries** (8 min): UniversalTelegramBot and ArduinoJson; Add Wi-Fi details, token and chat ID to the code
- **Step 3 — Wire the PIR sensor** (7 min): HC-SR501: VCC to VIN (5V), GND to GND, OUT to GPIO 27; PIR = passive infrared, senses body heat moving
- **Step 4 — Send an alert on motion** (10 min): Call sendMessage() when the pin goes HIGH; Add a 30-second gap so you are not spammed
- **Step 5 — Test and fix** (5 min): Walk past and check the phone; Use Serial Monitor to see Wi-Fi and send status
- **Step 6 — Wrap-up and next steps** (5 min): Use the same alert for gas, water or fire sensors; Next: reply to the bot to switch things on

- **Build:** A Telegram bot; ESP32 motion sensor that sends phone alerts
- **Kit per team:** 1 × ESP32 DevKit V1; 1 × HC-SR501 PIR sensor; 3 × female-to-female jumper wires; 1 × micro-USB data cable
- **Prerequisites:** Laptop with Arduino IDE 2 installed (one per team); Telegram app on a phone; Basic idea of uploading code to a board helps
- [ ] Wording reviewed

### 5. Arduino in 45 Minutes: Blink, Button, Buzzer — 45 min

*Write your first three Arduino programs and finish with a working doorbell.*

Arduino Uno is a small board you program to control lights, sounds and sensors. Students blink an LED, read a push button, and use the button to sound a buzzer. They leave able to write and upload simple Arduino code on their own.

- **Step 1 — Meet the Arduino Uno and IDE** (8 min): Pins, USB port and power; setup() runs once, loop() runs forever
- **Step 2 — Blink an LED** (10 min): Pin 13 → 220 Ω resistor → LED → GND; digitalWrite() and delay(); Change the speed of the blink
- **Step 3 — Read a push button** (10 min): Use INPUT_PULLUP so no extra resistor is needed; digitalRead() and Serial Monitor
- **Step 4 — Button-controlled buzzer** (12 min): Active buzzer on pin 8; if button pressed → buzzer on; Make a simple doorbell
- **Step 5 — Wrap-up and next steps** (5 min): Recap of the three programs; Ideas: traffic light, reaction game

- **Build:** Blinking LED circuit; Button-controlled buzzer doorbell
- **Kit per team:** 1 × Arduino Uno with USB cable; 1 × breadboard; 1 × LED and 1 × 220 Ω resistor; 1 × push button; 1 × 5 V active buzzer; 6 × jumper wires
- **Prerequisites:** No prior experience needed; Laptop with Arduino IDE 2 installed (one per team)
- [ ] Wording reviewed

### 6. Read Any Sensor: Temperature, Distance and Light — 50 min

*Read temperature, distance and light on an Arduino and print real values on screen.*

Sensors turn the real world into numbers. Students connect three common sensors to an Arduino Uno — DHT11, HC-SR04 and an LDR — and print their values in Serial Monitor. They leave knowing the three main ways sensors talk to a board.

- **Step 1 — Digital vs analog sensors** (8 min): Digital = data signal, analog = changing voltage; Analog pins A0–A5 give 0 to 1023
- **Step 2 — Temperature with DHT11** (12 min): DATA to pin 2, install DHT sensor library; Print °C and humidity
- **Step 3 — Distance with HC-SR04** (13 min): Trig to pin 9, Echo to pin 10; Time the echo with pulseIn(); Distance (cm) = time × 0.034 ÷ 2
- **Step 4 — Light with an LDR** (12 min): LDR + 10 kΩ resistor as a voltage divider on A0; Cover the LDR and watch the value change
- **Step 5 — Wrap-up and next steps** (5 min): Pick a sensor for a project idea; Next: add an LED or buzzer to react to readings

- **Build:** An Arduino reading temperature, distance and light together
- **Kit per team:** 1 × Arduino Uno with USB cable; 1 × DHT11 module; 1 × HC-SR04 ultrasonic sensor; 1 × LDR and 1 × 10 kΩ resistor; 1 × breadboard; 10 × jumper wires
- **Prerequisites:** No prior experience needed; Laptop with Arduino IDE 2 installed (one per team)
- [ ] Wording reviewed

### 7. Make a Local Server and Host Your Website on It — 60 min

*Your own web page, served from your laptop and opened on your phone over the same Wi-Fi.*

A server is just a program that waits for requests and sends back pages. Students first serve a folder with Python's built-in server, then build a one-page Flask app and open it from their phone on the same Wi-Fi. They leave knowing how IP addresses, ports and the firewall fit together.

- **Step 1 — Understand what a server is** (8 min): Client, server, request and response; IP address and port in simple words; localhost vs your laptop's Wi-Fi IP
- **Step 2 — Serve a folder with Python** (12 min): Write a small index.html; Run python -m http.server 8000 in that folder; Open http://localhost:8000 in the browser
- **Step 3 — Build a one-page Flask app** (20 min): A route that returns HTML; Pass a value from Python into the page; Run with app.run(host="0.0.0.0", port=5000)
- **Step 4 — Open it from your phone** (15 min): Find your IP with ipconfig (Windows) or ip addr (Linux); Allow Python through the firewall on private networks; Visit http://<laptop-ip>:5000 on the phone
- **Step 5 — Wrap-up and next steps** (5 min): Why this is not on the public internet; Where to go next: Django's runserver and free hosting

- **Build:** A static page served with python -m http.server; A one-page Flask app reachable from a phone
- **Kit per team:** — (laptop only)
- **Prerequisites:** Laptop with Python 3.10+ installed; Flask installed (pip install flask); A smartphone
- [ ] Wording reviewed

### 8. Put Your Project Online for Free — 50 min

*A live public link for your static site and your Python app, both on free hosting.*

Students learn the difference between a static site and an app that needs a running server. They publish an HTML page with GitHub Pages, then deploy a small Flask app on a free hosting tier such as Render. They leave with two public links they can share.

- **Step 1 — Static site vs app** (5 min): Static: only HTML, CSS and JS files; App: Python code must keep running on a server
- **Step 2 — Publish a page on GitHub Pages** (15 min): Push index.html to a public repo; Settings → Pages → deploy from the main branch; Open the username.github.io link
- **Step 3 — Prepare a Flask app for hosting** (10 min): Add requirements.txt with flask and gunicorn; Read the port from the PORT environment variable; Push the app to GitHub
- **Step 4 — Deploy on a free tier** (15 min): Create a web service from the GitHub repo; Set the build command and start command (gunicorn app:app); Read the deploy logs and open the live URL
- **Step 5 — Wrap-up and next steps** (5 min): Free-tier limits: apps may sleep when idle, so the first load is slow; Never commit passwords; use environment variables

- **Build:** A static site on GitHub Pages; A Flask app deployed on a free hosting tier
- **Kit per team:** — (laptop only)
- **Prerequisites:** Laptop with Git and Python 3 installed; A free GitHub account; Basic git push (or attend our Git workshop first)
- [ ] Wording reviewed

### 9. Git and GitHub in 45 Minutes — 45 min

*Your own GitHub repo with real commits, a branch and a merged pull request.*

Git saves snapshots of your project so you can go back and work with others safely. Students make commits, push to GitHub, create a branch and merge it with a pull request. They leave with a working repo and a one-page command sheet.

- **Step 1 — Why version control** (5 min): Saving snapshots instead of final_v2_real.zip; Git (on your laptop) vs GitHub (online)
- **Step 2 — Make your first commits** (12 min): git config, git init, git status; git add and git commit -m; git log to see history
- **Step 3 — Push to GitHub** (10 min): Create an empty repo on GitHub; git remote add origin and git push -u origin main; Sign in through the browser or a personal access token
- **Step 4 — Branch and pull request** (13 min): git switch -c feature; Push the branch and open a pull request; Merge on GitHub, then git pull
- **Step 5 — Wrap-up and next steps** (5 min): Writing a good README and .gitignore; Daily habit: commit small, commit often

- **Build:** A GitHub repo with several commits and a merged pull request
- **Kit per team:** — (laptop only)
- **Prerequisites:** Laptop with Git installed; A free GitHub account; No prior experience needed
- [ ] Wording reviewed

### 10. Build Your First REST API with Python — 60 min

*A working FastAPI app with GET and POST endpoints you can test in the browser.*

An API lets one program ask another for data using URLs and JSON. Students build a small to-do API in FastAPI, test it on the built-in /docs page, and add input checking. They leave with code they can reuse in a project or mobile app.

- **Step 1 — What is a REST API** (8 min): URL, HTTP method and JSON in simple words; GET reads data, POST creates data; Status codes: 200, 201, 404
- **Step 2 — Write your first endpoint** (12 min): Create main.py with app = FastAPI(); A GET route that returns a dict; Run with fastapi dev main.py and open /docs
- **Step 3 — Add path and query parameters** (12 min): GET /todos/{todo_id}; Optional query parameter for filtering; Return 404 with HTTPException
- **Step 4 — POST with a data model** (15 min): Define a Pydantic model for a to-do; Add items to an in-memory list; Test every endpoint on /docs
- **Step 5 — Call it from Python** (8 min): Use the requests library to GET and POST; Read the JSON response
- **Step 6 — Wrap-up and next steps** (5 min): Next: save data in SQLite; Deploy it on free hosting

- **Build:** A FastAPI to-do API with GET and POST endpoints
- **Kit per team:** — (laptop only)
- **Prerequisites:** Laptop with Python 3.10+; pip install "fastapi[standard]" requests; Basic Python (functions, lists, dicts)
- [ ] Wording reviewed

### 11. Turn a Raspberry Pi into a Home Server — 60 min

*A headless Raspberry Pi on the network, serving a web page and a shared folder.*

A Raspberry Pi is a small, low-power Linux computer that can run all day as a server. Teams flash the OS, log in over SSH, install a web server and share a folder on the network. They leave knowing the basic Linux commands to run their own home server.

- **Step 1 — Flash the OS** (12 min): Raspberry Pi Imager: choose Raspberry Pi OS Lite; Set hostname, user, password and enable SSH in the settings; Insert the card and power up
- **Step 2 — Log in over SSH** (10 min): ssh user@hostname.local; Find the Pi's IP from the router if .local fails; Basic commands: ls, cd, sudo, apt update
- **Step 3 — Install a web server** (13 min): sudo apt install nginx; Edit /var/www/html/index.html; Open the Pi's IP in a laptop browser
- **Step 4 — Share a folder** (15 min): Install Samba and add a shared folder; Open the share from Windows or a phone file app; Safe shutdown with sudo shutdown now
- **Step 5 — Keep it running** (5 min): Fixed IP through the router's DHCP reservation; Update regularly and use strong passwords
- **Step 6 — Wrap-up and next steps** (5 min): Ideas: media server, sensor dashboard, network ad blocker; Why not to expose it to the internet before learning security

- **Build:** A headless Raspberry Pi running nginx and a Samba file share
- **Kit per team:** 1 × Raspberry Pi 4 or 5; 1 × 32 GB microSD card (Class 10); 1 × official USB-C power supply; 1 × Ethernet cable; 1 × microSD card reader
- **Prerequisites:** Laptop with Raspberry Pi Imager installed; SSH client (built into Windows 10/11, macOS and Linux); No prior Linux experience needed
- [ ] Wording reviewed

### 12. Run an AI Model on Your Own Laptop (No Internet) — 45 min

*A small language model chatting on your laptop offline, plus a Python script that talks to it.*

Language models do not have to run in the cloud; small ones run fine on a normal laptop. Students run a 1–3 billion parameter model with Ollama, compare model sizes, and call it from Python. They leave with an offline AI chat they control.

- **Step 1 — How local AI works** (7 min): Model file, parameters and RAM in simple words; Smaller models are faster but make more mistakes; Rough guide: a 1B model needs about 2 GB free RAM, a 3B model about 4 GB
- **Step 2 — Run your first model** (10 min): ollama run llama3.2:1b (or gemma3:1b); Chat, then turn Wi-Fi off and chat again; ollama list and ollama rm
- **Step 3 — Compare and control** (10 min): Try a 3B model if RAM allows; Give it a system prompt with /set system; Watch RAM use in Task Manager
- **Step 4 — Call it from Python** (13 min): pip install ollama; Send a message and print the reply; The same model is served at localhost:11434
- **Step 5 — Wrap-up and next steps** (5 min): Local AI limits: speed, mistakes, no live data; Next: chat with your PDFs using local AI

- **Build:** An offline AI chat on their laptop; A Python script that calls the local model
- **Kit per team:** — (laptop only)
- **Prerequisites:** Laptop with 8 GB RAM (4 GB works for the smallest models); Ollama installed and a small model downloaded beforehand; Python 3 for the last step
- [ ] Wording reviewed

### 13. Build a Simple AI Agent in Python — 60 min

*A plain-Python agent loop where an AI model decides when to use two tools you wrote.*

An AI agent is a loop: the model reads the task, picks a tool, sees the result and decides what to do next. Students write this loop in plain Python with two tools, a calculator and a notes file. They leave understanding what agent frameworks do under the hood.

- **Step 1 — What makes an agent** (8 min): Chatbot vs agent: the model can ask to run tools; The loop: think, act, observe, repeat; Why we cap the number of steps
- **Step 2 — Write two tools** (12 min): calculate(a, op, b) for simple maths (no eval); save_note(text) that appends to a file; Describe each tool with a name, description and parameters
- **Step 3 — Call the model with tools** (12 min): Send messages plus tool descriptions; Read the tool call the model returns; Print which tool and arguments it chose
- **Step 4 — Close the loop** (15 min): Run the tool and add the result to messages; Repeat until the model gives a final answer; Stop after 5 steps to avoid endless loops
- **Step 5 — Test and break it** (8 min): Give a task that needs both tools; See what happens with an unclear request
- **Step 6 — Wrap-up and next steps** (5 min): Safety: only give an agent tools it should use; Next: add a file-reading or search tool

- **Build:** A plain-Python agent loop with two tools
- **Kit per team:** — (laptop only)
- **Prerequisites:** Laptop with Python 3.10+; Ollama with a tool-calling model (e.g. llama3.2:3b), or a free LLM API key; Basic Python (functions, dicts, loops)
- [ ] Wording reviewed

### 14. Chat with Your Own PDF Notes Using AI — 60 min

*A Python script that answers questions from your PDF notes and shows the page the answer came from.*

RAG (retrieval-augmented generation) means first finding the right parts of your documents, then asking the AI to answer only from them. Students split a PDF into chunks, turn them into embeddings, search for the closest chunks and send them to a model. They leave with a working notes assistant.

- **Step 1 — Why RAG** (8 min): AI models don't know your notes; Four steps: split, embed, search, answer; Embeddings: text turned into numbers that capture meaning
- **Step 2 — Read and split the PDF** (12 min): Extract text page by page with pypdf; Split into chunks of about 500 characters with some overlap; Keep the page number with each chunk
- **Step 3 — Embed the chunks** (12 min): Get an embedding for each chunk from nomic-embed-text; Store them in a NumPy array
- **Step 4 — Search and answer** (15 min): Embed the question and find the top 3 chunks by cosine similarity; Build a prompt: answer only from these chunks; Print the answer with the page number
- **Step 5 — Test with tricky questions** (8 min): Ask something that is not in the notes; Change chunk size and compare answers
- **Step 6 — Wrap-up and next steps** (5 min): Limits: scanned PDFs need OCR first; Next: a vector database and a simple web UI

- **Build:** A command-line RAG assistant for their PDF notes
- **Kit per team:** — (laptop only)
- **Prerequisites:** Laptop with Python 3.10+ and 8 GB RAM; Ollama with a small chat model and nomic-embed-text pulled (or a free LLM API key); pip install pypdf numpy ollama
- [ ] Wording reviewed

### 15. Prompt Writing Basics for Engineers — 40 min

*A personal set of tested prompt templates for coding, debugging and study tasks.*

A prompt is the instruction you give an AI model, and small changes give very different results. Students rewrite weak prompts using role, context, task, format and examples, and learn to check answers. They leave with a prompt template sheet for engineering work.

- **Step 1 — Why prompts matter** (5 min): Same question, two prompts, two results; AI can sound sure and still be wrong
- **Step 2 — The five-part prompt** (10 min): Role, context, task, format, constraints; Rewrite a vague prompt together
- **Step 3 — Examples and step-by-step** (10 min): Give one or two examples of the output you want; Ask it to list assumptions before answering
- **Step 4 — Engineering use cases** (10 min): Explain an error message along with your code; Turn lab readings into a table; Summarise a datasheet section
- **Step 5 — Wrap-up and next steps** (5 min): Check facts, units and formulas yourself; Follow your college rules on AI use in assignments

- **Build:** A personal prompt template sheet with three tested prompts
- **Kit per team:** — (laptop only)
- **Prerequisites:** Laptop with a browser; Free account on any AI chat assistant; No prior experience needed
- [ ] Wording reviewed

### 16. Detect Faces and Objects with Python — 60 min

*A webcam app that boxes faces, then labels everyday objects with a pretrained model.*

Computer vision lets a program find things in images. Students open the webcam with OpenCV, detect faces with a ready-made Haar cascade, then use a small pretrained YOLO model to label objects like phones, bottles and people. They leave with two working detection scripts.

- **Step 1 — How a computer sees** (8 min): An image is a grid of pixel numbers; Detection means finding a box and a label; Pretrained models: already trained on many images
- **Step 2 — Open the webcam** (10 min): cv2.VideoCapture(0) and a read loop; Show frames with cv2.imshow, quit with q; Convert frames to grayscale
- **Step 3 — Detect faces** (15 min): Load haarcascade_frontalface_default.xml from cv2.data.haarcascades; detectMultiScale and draw rectangles; Tune scaleFactor and minNeighbors
- **Step 4 — Detect objects** (15 min): Load the small YOLO model (yolo11n.pt); Run it on each frame and draw labels; Show only objects above a confidence score
- **Step 5 — Count and compare** (7 min): Count people or faces in the frame; Compare speed: Haar vs YOLO
- **Step 6 — Wrap-up and next steps** (5 min): Privacy: ask before recording people; Next: train on your own objects

- **Build:** A webcam face detector; A webcam object detector with labels
- **Kit per team:** — (laptop only)
- **Prerequisites:** Laptop with webcam and Python 3.10+; pip install opencv-python ultralytics; Basic Python
- [ ] Wording reviewed

### 17. Soldering Basics: Make a Blinking LED Board — 50 min

*Solder your first small board safely and take home a working blinking LED.*

Soldering joins parts to a board with melted metal. Students learn the safety rules, practise a few joints, then solder a small blinking LED board. Everyone leaves with a working board.

- **Step 1 — Learn the safety rules** (8 min): Iron is hot (about 350 °C) — it always goes back in the stand; Wear safety glasses; use lead-free solder only; Wash hands after soldering
- **Step 2 — Meet the iron and the parts** (7 min): Iron, stand, damp sponge, solder wire; LED, resistor, battery holder and their legs (+ and −)
- **Step 3 — Practise good joints** (12 min): Heat the pad and leg together, then feed solder; A good joint is shiny and cone-shaped; Trim the extra leg with a cutter
- **Step 4 — Solder the blinking LED board** (11 min): Place parts the right way round; Solder one joint at a time; Check for bridges between pads
- **Step 5 — Test and fix** (7 min): Insert the battery and watch it blink; No blink? Check LED direction and dull joints
- **Step 6 — Wrap-up and next steps** (5 min): Recap the safety rules; Ideas for your next soldering kit

- **Build:** A soldered blinking LED board
- **Kit per team:** 1 temperature-controlled soldering iron with stand and damp sponge; 1 roll lead-free solder wire; 1 pair safety glasses per student; 1 blinking LED kit per student (PCB, LED, resistors, battery holder); 1 side cutter and 1 practice board
- **Prerequisites:** No prior experience needed; School students: one adult supervisor per table
- [ ] Wording reviewed

### 18. Use a Multimeter the Right Way — 40 min

*Measure voltage, current, resistance and continuity correctly and safely on real circuits.*

A multimeter measures voltage, current and resistance. Students learn which dial setting and socket to use, then measure a small battery-powered circuit. They leave knowing how to test and debug a circuit without damaging the meter.

- **Step 1 — Know the meter** (7 min): Dial settings: V, A, Ω, continuity beep; Sockets: COM, VΩ and the A socket
- **Step 2 — Measure voltage and resistance** (10 min): Voltage is measured across a part (in parallel); Read resistor values and compare with colour bands; Pick the right range or use auto-range
- **Step 3 — Measure current safely** (10 min): Current is measured in series — break the circuit; Move the red lead to the A/mA socket; Why the meter fuse blows and how to avoid it
- **Step 4 — Find faults with continuity** (8 min): Check wires, switches and solder joints for a beep; Power off before resistance and continuity tests
- **Step 5 — Wrap-up and next steps** (5 min): Safety checklist recap; Practice task for the lab

- **Build:** A filled-in measurement sheet for a simple LED circuit
- **Kit per team:** 1 digital multimeter with leads; 1 breadboard with 9 V or 2×AA battery circuit (LED + resistors); 5 assorted resistors; 1 faulty-wire sample
- **Prerequisites:** Basic idea of voltage and current
- [ ] Wording reviewed

### 19. Design Your First PCB in KiCad — 60 min

*Draw a tiny LED board in KiCad, from schematic to layout to Gerber files ready to order.*

A PCB (printed circuit board) holds and connects parts with copper tracks. Students draw a tiny board with an LED, a resistor and a 2-pin connector in KiCad. They leave with a finished design and Gerber files (the files a PCB maker needs).

- **Step 1 — Tour KiCad and start a project** (8 min): Project, schematic and PCB editors; Create a new project and save it
- **Step 2 — Draw the schematic** (15 min): Add LED, resistor and 2-pin connector symbols; Wire them and add labels; Run the electrical rules check (ERC)
- **Step 3 — Pick footprints** (7 min): Footprint = the copper pads for a part; Assign through-hole footprints
- **Step 4 — Lay out the board** (15 min): Draw the board outline; Place parts and route tracks; Run the design rules check (DRC)
- **Step 5 — Export Gerber files** (10 min): Plot Gerber and drill files; Check them in the Gerber viewer; Zip files for a PCB maker
- **Step 6 — Wrap-up and next steps** (5 min): Recap the schematic → layout → Gerber flow; Ideas for a second board

- **Build:** A KiCad project with schematic and PCB layout; A Gerber zip ready to send to a PCB maker
- **Kit per team:** — (laptop only)
- **Prerequisites:** Laptop with KiCad (latest stable) installed; Basic idea of an LED and a resistor
- [ ] Wording reviewed

### 20. Make a Motor Move: DC Motor + Driver — 45 min

*Spin a DC motor forward, backward and at different speeds using a motor driver and Arduino.*

An Arduino pin cannot power a motor directly, so we use a motor driver board (L298N or L9110). Students wire a DC motor, upload a ready sketch and change direction and speed. They leave with code they can reuse for a robot car.

- **Step 1 — Why a motor needs a driver** (7 min): Arduino pins give very little current; The driver is a switch that handles motor power; Safety: battery power only, keep fingers off the wheel
- **Step 2 — Wire motor, driver and Arduino** (12 min): Motor to driver outputs, battery to driver power; Two direction pins and one speed pin to Arduino; Common ground between Arduino and driver
- **Step 3 — Forward, backward, stop** (10 min): Upload the starter sketch; Change HIGH/LOW to change direction
- **Step 4 — Control the speed** (11 min): PWM = switching fast to set speed; Change analogWrite values from 0 to 255; Add a delay to make a short sequence
- **Step 5 — Wrap-up and next steps** (5 min): How two motors make a robot car; Where to find the code

- **Build:** A DC motor running forward, backward and at chosen speeds
- **Kit per team:** 1 Arduino Uno with USB cable; 1 L298N or L9110 motor driver; 1–2 BO DC motors with wheels; 1 battery pack (4×AA or 2×18650 in a holder); 10 jumper wires
- **Prerequisites:** No prior experience needed; School students: one adult supervisor per table
- [ ] Wording reviewed

### 21. Control a Servo Motor (Robot Arm Basics) — 40 min

*Turn a servo to any angle with Arduino and a knob, the first step to a robot arm.*

A servo motor turns to an exact angle, which is how robot arm joints move. Students wire a servo to an Arduino, set angles in code and then control it with a knob (potentiometer). They leave knowing how one joint of a robot arm works.

- **Step 1 — What is a servo?** (6 min): A servo turns to an angle from 0° to 180°; Three wires: power, ground, signal
- **Step 2 — Wire and sweep** (10 min): Connect the servo to 5 V, GND and pin 9; Upload the Sweep example and watch it move
- **Step 3 — Set exact angles** (9 min): Use servo.write(angle) to go to 0°, 90°, 180°; Make a simple wave or pick-and-drop sequence
- **Step 4 — Control it with a knob** (10 min): Read the potentiometer with analogRead; Use map() to turn 0–1023 into 0–180°; How two servos make a simple arm
- **Step 5 — Wrap-up and next steps** (5 min): Recap: angle, signal, power; Ideas: add a gripper or a second joint

- **Build:** A servo that moves to set angles and follows a knob
- **Kit per team:** 1 Arduino Uno with USB cable; 1–2 SG90 micro servos with horns; 1 10 kΩ potentiometer; 1 breadboard and 10 jumper wires
- **Prerequisites:** No prior experience needed; School students: one adult supervisor per table
- [ ] Wording reviewed

### 22. Line-Follower Robot: How the Sensor Works — 60 min

*Understand IR line sensors and the simple logic that keeps a robot on a black line.*

A line-follower robot uses two IR sensors to see a black line and steers its motors to stay on it. Students test the sensors, write the left/right logic and run it on a demo chassis. They leave able to explain and tune a basic line follower.

- **Step 1 — How an IR sensor sees a line** (10 min): IR LED sends light; white reflects, black absorbs; Sensor output is HIGH or LOW; Adjust the sensitivity knob
- **Step 2 — Read both sensors** (10 min): Wire left and right sensors to Arduino; Print readings on the Serial Monitor
- **Step 3 — Write the steering logic** (12 min): Both on white → go straight; Left sees black → turn left; right sees black → turn right; Both on black → stop
- **Step 4 — Connect motors through the driver** (8 min): Two motors on the L298N driver; Turning = one wheel slower or stopped
- **Step 5 — Run and tune on the track** (15 min): Test on the black-tape track; Fix sensor height and speed; Teams take turns on the demo chassis
- **Step 6 — Wrap-up and next steps** (5 min): Recap sensor → logic → motor; Next: PID control for smoother turns

- **Build:** A working two-sensor line-follower on a demo chassis
- **Kit per team:** 1 demo robot chassis with 2 BO motors and wheels; 1 Arduino Uno with USB cable; 2 IR line sensor modules; 1 L298N motor driver; 1 battery pack (2×18650 in holder) and jumper wires
- **Prerequisites:** Basic Arduino upload experience helps; No soldering needed
- [ ] Wording reviewed

### 23. Solar Panel Basics: Charge a Battery Safely — 45 min

*Measure a solar panel's output and use it to charge a lithium cell safely with a TP4056.*

A solar panel turns sunlight into electricity, but a battery needs a proper charger. Students measure a 6 V panel with a multimeter and wire it to a TP4056 charger module to charge an 18650 cell. They leave understanding voltage, current and safe lithium charging.

- **Step 1 — How a solar panel works** (8 min): Sunlight → electricity in silicon cells; Read the panel label: volts and watts
- **Step 2 — Measure voltage and current** (10 min): Multimeter on DC volts: open-circuit voltage; Multimeter on 10 A range: short-circuit current; Compare sun, shade and cloud
- **Step 3 — Lithium battery safety** (8 min): 18650 cell full at 4.2 V — never overcharge; Why a TP4056 module with protection is needed; Never short, puncture or heat a cell
- **Step 4 — Wire panel → TP4056 → cell** (14 min): Panel + via a 1N5819 diode to IN+, − to IN−; Cell in holder on B+ and B−; Red LED = charging, blue/green LED = full
- **Step 5 — Wrap-up and next steps** (5 min): Where this is used: solar lights, power banks; Next: add an Arduino to log voltage

- **Build:** A working solar charger for one 18650 lithium cell
- **Kit per team:** 1 × 6 V 1–2 W mini solar panel; 1 × TP4056 module with protection (OUT+/OUT− type); 1 × 18650 Li-ion cell in a holder; 1 × 1N5819 Schottky diode; 1 × digital multimeter; Jumper wires with crocodile clips
- **Prerequisites:** No prior experience needed
- [ ] Wording reviewed

### 24. Electricity Basics: Build Simple Circuits — 40 min

*Light a bulb with a battery and switch, and see how series and parallel circuits differ.*

Electricity flows in a closed loop called a circuit. Students build circuits with a battery, a bulb or LED and a switch, then compare series and parallel. No soldering, only clip wires.

- **Step 1 — What is a circuit?** (7 min): Electricity needs a full loop to flow; Safety: only small batteries, never wall sockets
- **Step 2 — Light a bulb** (8 min): Connect battery, bulb and wires with clips; Add a switch to turn it on and off
- **Step 3 — Series circuit** (10 min): Two bulbs in one line; Remove one bulb — what happens?
- **Step 4 — Parallel circuit** (10 min): Two bulbs on separate paths; Compare brightness with series; Why homes use parallel wiring
- **Step 5 — Wrap-up and next steps** (5 min): Quick quiz: series or parallel?; Try-at-home idea: lemon battery

- **Build:** A switch-controlled bulb circuit; Series and parallel circuits with two bulbs
- **Kit per team:** 2 AA batteries in a holder; 2 small bulbs with holders (or LEDs with resistors); 1 slide switch; 6 crocodile-clip wires
- **Prerequisites:** No prior experience needed; One adult supervisor per table
- [ ] Wording reviewed

### 25. Breadboard Fun: LEDs, Switches and Buzzers — 40 min

*Build LED, switch and buzzer circuits on a breadboard and make a simple doorbell.*

A breadboard lets you build circuits by pushing parts into holes, with no soldering. Students light LEDs, add a push button and make a buzzer doorbell. They learn why an LED needs a resistor.

- **Step 1 — How a breadboard works** (7 min): Rows of holes are joined inside; Long side rails carry + and −
- **Step 2 — Light an LED** (10 min): LED long leg is +; Add a resistor so the LED does not burn out
- **Step 3 — Add a push button** (8 min): Press to close the circuit; Make the LED light only when pressed
- **Step 4 — Make a buzzer doorbell** (10 min): Swap the LED for a buzzer; Add a second LED that lights with the bell
- **Step 5 — Wrap-up and next steps** (5 min): Show your doorbell; Idea: a quiz buzzer at home

- **Build:** An LED circuit with a push button; A buzzer doorbell
- **Kit per team:** 1 half-size breadboard; 1 battery pack (2×AA or 9 V with clip); 3 LEDs and 3 resistors (330 Ω–1 kΩ); 1 push button and 1 buzzer; 10 jumper wires
- **Prerequisites:** No prior experience needed; One adult supervisor per table
- [ ] Wording reviewed

### 26. Block Coding with Arduino — 45 min

*Program an Arduino with drag-and-drop blocks to blink LEDs and react to a button.*

Block coding means building a program by snapping blocks together instead of typing. Students use a free block editor to program an Arduino to blink an LED, make a traffic light and react to a button.

- **Step 1 — Meet the Arduino and the block editor** (8 min): Arduino is a tiny computer that controls lights and motors; Blocks snap together like puzzle pieces
- **Step 2 — Blink an LED** (10 min): Use 'set pin HIGH/LOW' and 'wait' blocks; Upload and change the blink speed
- **Step 3 — Make a traffic light** (12 min): Three LEDs: red, yellow, green; Use a 'repeat forever' loop
- **Step 4 — React to a button** (10 min): Use an 'if' block to check the button; Press the button to change the light
- **Step 5 — Wrap-up and next steps** (5 min): Show your traffic light; Free tools to keep coding at home

- **Build:** A blinking LED program; A traffic light with a button
- **Kit per team:** 1 Arduino Uno with USB cable; 1 breadboard; 3 LEDs (red, yellow, green) with resistors; 1 push button; 10 jumper wires
- **Prerequisites:** No prior experience needed; Basic computer use (mouse and typing)
- [ ] Wording reviewed

### 27. How ChatGPT Works, Explained Simply and Safely — 40 min

*Understand how AI chatbots answer questions, where they go wrong, and how to use them honestly.*

ChatGPT is a large language model, a program that predicts the next word based on lots of text it has read. The trainer runs a live demo on the projector while students guess, test and discuss. Students learn where AI makes mistakes and how to use it honestly and safely.

- **Step 1 — Guess the next word** (8 min): A class game: finish the sentence; AI does the same, one word at a time
- **Step 2 — How the model learns** (8 min): It learns patterns from a lot of text; It does not 'know' facts like a person
- **Step 3 — Live demo: good and bad answers** (10 min): Teacher-led demo on the projector; Spot a confident but wrong answer; Why you must check facts
- **Step 4 — Use it honestly and safely** (9 min): Copying AI work as your own is plagiarism; Never share your name, address, photos or passwords; Use AI to explain, not to do homework for you
- **Step 5 — Wrap-up and next steps** (5 min): Three rules to remember; Ask a teacher before using AI for school work

- **Build:** A team list of 'check before you trust' rules
- **Kit per team:** — (laptop only)
- **Prerequisites:** No prior experience needed; No student accounts needed
- [ ] Wording reviewed

### 28. Make a Working Model for the Science Exhibition — 60 min

*Build one simple working model, like a water-level alarm, and learn to explain it to judges.*

A working model shows a science idea in action. Each team picks one simple model, a water-level alarm or a syringe hydraulic arm, and builds it. Teams then practise a short explanation for exhibition judges.

- **Step 1 — Pick your model** (7 min): Option A: water-level alarm (buzzer rings when water is full); Option B: hydraulic arm using syringes and water; Safety: no wall power, careful with scissors
- **Step 2 — Learn the science** (10 min): Water conducts electricity and completes the circuit; Liquids push back when squeezed (Pascal's law)
- **Step 3 — Build the model** (23 min): Follow the step-by-step picture sheet; Fix wires or pipes with tape and glue; Adult helps with cutting
- **Step 4 — Test and improve** (7 min): Does the buzzer ring? Does the arm lift?; Fix leaks or loose wires
- **Step 5 — Practise explaining to judges** (8 min): Say: problem, how it works, where it is used; One-minute talk per team
- **Step 6 — Wrap-up and next steps** (5 min): Ideas to improve your model at home; Make a simple chart for your stall

- **Build:** A working water-level alarm or syringe hydraulic arm
- **Kit per team:** Water-level alarm: 1 buzzer, 1 9 V battery with clip, 1 BC547 transistor, 1 resistor, wires, small plastic container; Hydraulic arm: 4–6 syringes (10 ml), 1 m plastic tube, cardboard or ice-cream sticks, glue gun (adult use); Tape, scissors, cardboard base
- **Prerequisites:** No prior experience needed; One adult supervisor per table
- [ ] Wording reviewed
