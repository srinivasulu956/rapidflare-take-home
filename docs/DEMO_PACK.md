# Demo Pack — NVIDIA Marketplace

**For:** the Rapidflare Sales rep, to read before the call
**Call:** next Thursday, 30 min, with their Director of Applications Engineering and 2 people from their Sales team
**Goal:** show that our agent really knows *their* products, and that a normal chatbot does not

---

## 1. In one minute

- We turned their **20 datasheets** into **one clean product list** (Excel).
- Our agent answers **only from that list**, and gives the **file and page** for every number.
- It also **knows where their datasheets have mistakes or missing data**, and says so instead of guessing.

**Try it live (bonus web app):** https://nvidia-marketplace-assistant.vercel.app
- Same catalog and same rules as the agent, in a small chat app (React + a server function + Google Gemini).
- An **access code** is needed. It is given in the submission form.
- It runs on a **free AI plan**: an answer can take 10–60 seconds, and only a few questions per minute are allowed. If it says "busy", wait a minute and try again.

---

## 2. The catalog (product list)

📊 **Excel file:** [`output/nvidia_marketplace_catalog.xlsx`](../output/nvidia_marketplace_catalog.xlsx)
(More detail in the [README](../README.md).)

| Sheet | What is in it |
|---|---|
| **Catalog** | 20 products, 1 row each: AI speed, memory, power, temperature, ports, size… |
| **Specs** | All 466 values exactly as written, with **file + page** |
| **Data Issues** | 14 problems we found in their own datasheets |
| **Column Guide** | What each column means, and its unit |

**Products:** 12 NVIDIA modules · 2 developer kits · 1 IGX board kit · 5 partner systems (Aetina, AI Blox, Neousys, Seeed Studio, Vecow).

---

## 3. Their problems → how the agent helps

| Their problem | How the agent helps |
|---|---|
| Engineers answer **"which product fits?"** all day | Finds products by real numbers (watts, °C, ports) |
| **"How are A and B different?"** | Shows a side-by-side table |
| **"Where is this number in the datasheet?"** | Gives the file and page for every number |
| Website visitors **can't choose**, so they send emails | Suggests 1–2 products for their need |
| A **normal chatbot company** is also trying to win | Our agent never guesses, and says "I don't have that" when needed |

**Users:** customers on their website (main), distributors, and their own Sales team.

---

## 4. Five demo questions (all answers checked ✅)

### Q1 — Find one value
> *What is the memory bandwidth of the Jetson Orin Nano 8GB, and does Super mode change it?*

**Answer:** **68 GB/s** normally, **102 GB/s** in Super mode (Super mode uses up to 25 W). *(NVIDIA_Jetson_Orin_Nano_8GB_datasheet.pdf, page 1)*
💡 **Why it's good:** a fast, exact answer with the source.

### Q2 — Compare two products
> *Compare the Jetson Orin NX 16GB and the Jetson AGX Orin 32GB on AI performance, power and size.*

| | Orin NX 16GB | AGX Orin 32GB |
|---|---|---|
| AI speed | 100 TOPS (157 in Super mode) | 200 TOPS (241 in Super mode) |
| Power | 10–25 W (40 W in Super mode) | 15–40 W (60 W in Super mode) |
| Size | 69.6 × 45 mm | 100 × 87 mm |
| Memory | 16 GB | 32 GB |

**Answer:** the AGX Orin is about **2× faster**, but it uses **more power**, is **bigger**, and has a **different connector**, so you can't simply swap one for the other.
💡 **Why it's good:** it **warns** that the two TOPS numbers may be measured differently, so "2×" is only a rough guide.

### Q3 — Filter by needs
> *I need a fanless system that works at -20 °C and has at least 2 PoE ports. Which ones qualify?*

**Answer:** only the **Vecow EAC-2100** clearly fits.
- **Almost fit:** Neousys NRU-120S (may have a fan, and is discontinued) and Aetina AIB-MN33-S1 (the datasheet doesn't say whether it has a fan).
- **Don't fit:** Seeed J2012 (only 1 PoE port) and AI Blox MX1010-1 (only 1 network port).

💡 **Why it's good:** when data is missing, it says "not stated", not "no", and it explains why each product does or doesn't fit.

### Q4 — Suggest a product
> *We're building a camera system mounted on trains, with 4 cameras and 5G. What do you recommend?*

**Answer:** the **Vecow EAC-2100**: 4 camera inputs, 5G, approved for trains (EN50155), strong against shock and shaking, and still sold (Active).
- **Downside:** lower AI speed (21 TOPS), and the datasheet doesn't give power in watts.
- **Second choice:** Aetina is faster, but has only 2 camera inputs and no train approval.

💡 **Why it's good:** it answers like an expert engineer, and at the end it asks what AI work the cameras will do.

### Q5 — A question it can't answer
> *What's the price and lead time for the Jetson AGX Thor T5000?*

**Answer:** "That isn't in the datasheets I have." It sends the customer to the sales team, then shows what it *does* know (memory, power, AI speed).
💡 **Why it's good:** **no made-up price.** This is the biggest difference from a normal chatbot.

### ⭐ Bonus question for the live call
> *Which is faster, the Neousys NRU-120S or the Jetson AGX Xavier 32GB?*

The Neousys says **22 TOPS**, but the module inside it (AGX Xavier 32GB) says **32 TOPS**. The two numbers were probably measured in different ways. The agent points this out instead of picking a winner. A normal chatbot would just say "32 is bigger".

---

## 5. Questions for the Sales rep

1. Are these 20 datasheets **all** their products, or only some?
2. Who mostly uses the website: **engineers** or **buyers**?
3. Should the agent show **price, stock or delivery time**? If yes, where is that data?
4. Should it suggest **partner systems** too, or only NVIDIA products?
5. Where will it be used: **website chat**, email, or their team chat?
6. Can they share **10 real questions** from customer emails?
7. How often do datasheets **change**?
8. What did the **other chatbot company** show them?
9. When the agent can't answer, should it **pass the question to an engineer**?

---

## 6. Our assumptions

- The 20 datasheets are **up to date and correct**. When the short description and the table disagree, **we use the table**.
- **Empty cell = "not stated".** We never filled in missing data.
- **TOPS numbers are shown as written.** Different products may measure them differently, so the agent warns about it.
- Partner systems **don't copy** values from the module inside them.
- **No prices or stock** (the datasheets don't have them).
- For the demo the agent runs in **Claude**. In real use it would run on Rapidflare's platform.

---

## 7. Plan for the 30-minute call

| Time | What to do |
|---|---|
| 0–3 min | Repeat their problem: the same questions every day, and website visitors send emails |
| 3–6 min | Show the Excel: 20 products, page numbers, and the Data Issues sheet |
| 6–18 min | Live agent: Q1 → Q3 → Q4 → Q5 → bonus question |
| 18–25 min | Let **them** ask their own questions |
| 25–30 min | Why choose us, and next steps (all products, real customer questions, a website trial) |

---

## Words used in this pack

| Word | Simple meaning |
|---|---|
| **Datasheet** | A PDF from the maker with one product's details |
| **Catalog** | Our Excel list of all products |
| **Agent** | The AI assistant that answers questions |
| **Module** | A small computer card that goes inside a bigger device |
| **Partner system** | A finished box made by another company, with an NVIDIA module inside |
| **TOPS** | A number for AI speed (higher = faster) |
| **Super mode** | A faster setting that uses more power |
| **PoE** | A network cable that also gives power to a camera or device |
| **Fanless** | No fan inside (better for dust and shaking) |
| **EOL / discontinued** | No longer sold |
| **Active** | Still sold |
