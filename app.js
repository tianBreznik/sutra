"use strict";

const YEAR = 2026;
const MONTH = 11; // December
const FIRST_DAY = 1;
const LAST_DAY = 25;

class DecemberPager {
  constructor() {
    this.date = new Date(YEAR, MONTH, FIRST_DAY);
    this.elements = {};
    this.timer = { inputFocussed: false };

    this.elements.main = document.createElement("div");
    this.elements.main.classList.add("pager");

    this.elements.datestr = document.createElement("div");
    this.elements.datestr.classList.add("datestr");

    this.elements.datestrDisplay = document.createElement("label");
    this.elements.datestrDisplay.setAttribute("for", "dateInput");

    this.elements.dateInput = document.createElement("input");
    this.elements.dateInput.setAttribute("type", "date");
    this.elements.dateInput.setAttribute("id", "dateInput");
    const dateTestValue = "a";
    this.elements.dateInput.setAttribute("value", dateTestValue);

    if (dateTestValue !== this.elements.dateInput.value) {
      this.dateInputSupported = true;
      this.elements.dateInput.setAttribute("min", this.dateAsString(FIRST_DAY));
      this.elements.dateInput.setAttribute("max", this.dateAsString(LAST_DAY));
      this.populateInput();
      this.elements.dateInput.addEventListener("change", () => {
        this.processInput();
      });
    } else {
      this.dateInputSupported = false;
      this.elements.dateInput.setAttribute("type", "text");
      this.populateInput();
      this.elements.dateInput.addEventListener("keyup", () => {
        this.processInput();
      });
    }

    this.elements.dateInput.addEventListener("focus", () => {
      this.inputFocus();
    });
    this.elements.dateInput.addEventListener("blur", () => {
      this.inputBlur();
    });

    this.elements.dateInputForm = document.createElement("form");
    this.elements.dateInputForm.appendChild(this.elements.datestrDisplay);
    this.elements.dateInputForm.appendChild(this.elements.dateInput);
    this.elements.dateInputForm.addEventListener("submit", (e) => {
      e.preventDefault();
      this.elements.dateInput.blur();
      return false;
    });

    this.elements.datestr.appendChild(this.elements.dateInputForm);

    this.elements.dayPrev = document.createElement("button");
    this.elements.dayPrev.classList.add("day", "prev");
    this.elements.dayPrev.textContent = "◀";
    this.elements.dayPrev.setAttribute("type", "button");
    this.elements.dayPrev.setAttribute("aria-label", "Previous day");
    this.elements.dayPrev.addEventListener("click", () => {
      this.moveDay(-1);
    });

    this.elements.dayNext = document.createElement("button");
    this.elements.dayNext.classList.add("day", "next");
    this.elements.dayNext.textContent = "▶";
    this.elements.dayNext.setAttribute("type", "button");
    this.elements.dayNext.setAttribute("aria-label", "Next day");
    this.elements.dayNext.addEventListener("click", () => {
      this.moveDay(1);
    });

    this.elements.controls = document.createElement("div");
    this.elements.controls.classList.add("controls");

    this.elements.dayDisplay = document.createElement("div");
    this.elements.dayDisplay.classList.add("display");

    this.elements.controls.appendChild(this.elements.dayPrev);
    this.elements.controls.appendChild(this.elements.datestr);
    this.elements.controls.appendChild(this.elements.dayNext);

    this.elements.main.appendChild(this.elements.controls);
    this.elements.main.appendChild(this.elements.dayDisplay);

    document.body.appendChild(this.elements.main);

    document.addEventListener("keydown", (e) => {
      if (e.key === "ArrowLeft") this.moveDay(-1);
      if (e.key === "ArrowRight") this.moveDay(1);
    });

    let touchStartX = 0;
    this.elements.dayDisplay.addEventListener(
      "touchstart",
      (e) => {
        touchStartX = e.changedTouches[0].screenX;
      },
      { passive: true }
    );
    this.elements.dayDisplay.addEventListener(
      "touchend",
      (e) => {
        const dx = e.changedTouches[0].screenX - touchStartX;
        if (Math.abs(dx) < 48) return;
        if (dx > 0) this.moveDay(-1);
        else this.moveDay(1);
      },
      { passive: true }
    );

    this.render();
  }

  dayIndex() {
    return this.date.getDate() - FIRST_DAY;
  }

  inRange(date) {
    return (
      date.getFullYear() === YEAR &&
      date.getMonth() === MONTH &&
      date.getDate() >= FIRST_DAY &&
      date.getDate() <= LAST_DAY
    );
  }

  render() {
    const index = this.dayIndex();
    const entry = POSITIONS[index];

    const day = document.createElement("div");
    day.classList.add("day");

    const img = document.createElement("img");
    img.src = entry.src;
    img.alt = entry.alt;
    img.decoding = "async";
    img.loading = "eager";

    day.appendChild(img);
    this.elements.dayDisplay.innerHTML = "";
    this.elements.dayDisplay.appendChild(day);

    this.dateStrDisplay();
    this.updateNavButtons();
    this.populateInput();
  }

  dateStrDisplay() {
    this.elements.datestrDisplay.textContent = this.date.toLocaleString(
      window.navigator.language,
      { day: "numeric", month: "long", year: "numeric" }
    );
    this.dateStrDisplayScale();
  }

  dateStrDisplayScale() {
    let fontSize = 2;
    const stepSize = -0.1;
    this.elements.datestrDisplay.style.fontSize = fontSize + "rem";

    const buttonHeight = this.elements.dayPrev.clientHeight;
    let displayHeight = this.elements.datestrDisplay.clientHeight;

    while (displayHeight > buttonHeight) {
      fontSize += stepSize;
      this.elements.datestrDisplay.style.fontSize = fontSize + "rem";
      displayHeight = this.elements.datestrDisplay.clientHeight;
    }
  }

  updateNavButtons() {
    const dom = this.date.getDate();
    this.elements.dayPrev.disabled = dom <= FIRST_DAY;
    this.elements.dayNext.disabled = dom >= LAST_DAY;
  }

  moveDay(amount) {
    const next = new Date(this.date);
    next.setDate(next.getDate() + amount);
    if (!this.inRange(next)) return;
    this.date = next;
    this.render();
  }

  populateInput() {
    this.elements.dateInput.value = this.dateAsString(this.date.getDate());
  }

  inputFocus() {
    this.timer.inputFocussed = new Date();
  }

  inputBlur() {
    this.timer.inputFocussed = false;
    this.populateInput();
  }

  processInput() {
    const dateArray = this.validateInput();
    if (dateArray == null) return false;
    const newDate = new Date(YEAR, MONTH, dateArray[2]);
    if (!this.inRange(newDate)) {
      this.populateInput();
      return false;
    }
    this.date = newDate;
    this.render();
    return true;
  }

  validateInput() {
    this.timer.inputFocussed = new Date();
    if (this.dateInputSupported) {
      const parsed = /^\s*(\d+)-(\d{1,2})-(\d{1,2}\s*)$/.exec(
        this.elements.dateInput.value
      );
      if (!parsed) return null;
      return [parseInt(parsed[1], 10), parseInt(parsed[2], 10), parseInt(parsed[3], 10)];
    }
    const arrayTest = /^\s*(\d+)-(\d{1,2})-(\d{1,2}\s*$)/g.exec(
      this.elements.dateInput.value
    );
    if (arrayTest == null) return null;
    arrayTest.shift();
    return arrayTest.map((str) => parseInt(str, 10));
  }

  dateAsString(dom) {
    const month = MONTH + 1;
    return (
      YEAR +
      "-" +
      (month > 9 ? month : "0" + month) +
      "-" +
      (dom > 9 ? dom : "0" + dom)
    );
  }
}

new DecemberPager();