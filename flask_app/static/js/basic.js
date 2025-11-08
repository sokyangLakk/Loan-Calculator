// Wait for the HTML to load before running JavaScript
document.addEventListener("DOMContentLoaded", () => {

    /***********************
     *  BASIC CALCULATOR
     ***********************/
    const basicDisplay = document.getElementById("basic-display");
    const basicHistory = document.getElementById("basic-history");

    let currentNumber = '';
    let previousNumber = '';
    let operation = null;
    let shouldResetScreen = false;

    // Number buttons
    document.querySelectorAll('.basic-btn.btn-number').forEach(button => {
        button.addEventListener('click', () => {
            if (button.textContent === '.' && currentNumber.includes('.')) return;
            if (basicDisplay.value === '0' || shouldResetScreen) resetScreen();
            currentNumber += button.textContent;
            basicDisplay.value = currentNumber;
        });
    });

    // Operator buttons
    document.querySelectorAll('.basic-btn.btn-operator').forEach(button => {
        button.addEventListener('click', () => {
            if (currentNumber === '') return;
            if (previousNumber !== '') calculate();
            operation = button.textContent;
            previousNumber = currentNumber;
            currentNumber = '';
            shouldResetScreen = true;
        });
    });

    // Equals button
    document.querySelector('[data-action="equals"]').addEventListener('click', () => {
        if (operation === null || shouldResetScreen) return;
        calculate();
        operation = null;
        shouldResetScreen = true;
    });

    // Clear button
    document.querySelector('[data-action="clear"]').addEventListener('click', () => {
        currentNumber = '';
        previousNumber = '';
        operation = null;
        basicDisplay.value = '0';
    });

    // Decimal button
    document.querySelector('[data-action="decimal"]').addEventListener('click', () => {
        if (shouldResetScreen) resetScreen();
        if (currentNumber === '') currentNumber = '0';
        if (currentNumber.includes('.')) return;
        currentNumber += '.';
        basicDisplay.value = currentNumber;
    });

    function resetScreen() {
        basicDisplay.value = '';
        shouldResetScreen = false;
    }

    function calculate() {
        let result;
        const prev = parseFloat(previousNumber);
        const current = parseFloat(currentNumber);
        
        if (isNaN(prev) || isNaN(current)) return;
        
        switch (operation) {
            case '+':
                result = prev + current;
                break;
            case '-':
                result = prev - current;
                break;
            case '×':
                result = prev * current;
                break;
            case '÷':
                result = prev / current;
                break;
            default:
                return;
        }
        
        // Add to history
        addBasicHistory(`${previousNumber} ${operation} ${currentNumber} = ${result}`);
        
        currentNumber = result.toString();
        basicDisplay.value = currentNumber;
        previousNumber = '';
        shouldResetScreen = true;
    }

    function addBasicHistory(entry) {
        const historyItem = document.createElement('p');
        historyItem.textContent = entry;
        basicHistory.prepend(historyItem);
    }


    /****************************
     *  SCIENTIFIC CALCULATOR
     ****************************/
    const sciDisplay = document.getElementById("sci-display");
    const sciHistory = document.getElementById("sci-history");
    const modeIndicator = document.getElementById("modeIndicator");

    let isDeg = true; // mode: true = DEG, false = RAD

    // Number buttons
    document.querySelectorAll(".sci-btn-number").forEach(button => {
        button.addEventListener("click", () => {
            const num = button.dataset.number;
            if (sciDisplay.value === "0") {
                sciDisplay.value = num;
            } else {
                sciDisplay.value += num;
            }
        });
    });

    // Operators (+, -, ×, ÷)
    document.querySelectorAll(".sci-btn-operator").forEach(button => {
        button.addEventListener("click", () => {
            sciDisplay.value += " " + button.textContent + " ";
        });
    });

    // Clear buttons (C, CE)
    document.querySelectorAll(".sci-btn-clear").forEach(button => {
        button.addEventListener("click", () => {
            sciDisplay.value = "0";
        });
    });

    // Equals (=)
    document.querySelector(".sci-btn-equals").addEventListener("click", () => {
        try {
            let expression = sciDisplay.value
                .replace(/×/g, "*")
                .replace(/÷/g, "/")
                .replace(/π/g, Math.PI)
                .replace(/e/g, Math.E);

            let result = eval(expression);
            sciDisplay.value = round(result);
            addSciHistory(`${expression} = ${round(result)}`);
        } catch {
            sciDisplay.value = "Error";
        }
    });

    // Scientific function buttons (sin, cos, tan, etc.)
    document.querySelectorAll(".sci-btn-function").forEach(button => {
        button.addEventListener("click", () => {
            const action = button.dataset.action;
            handleSciFunction(action);
        });
    });

    // Function: perform scientific operations
    function handleSciFunction(action) {
        let val = parseFloat(sciDisplay.value);
        if (isNaN(val)) val = 0;

        switch (action) {
            case "sin": sciDisplay.value = round(Math.sin(toRad(val))); break;
            case "cos": sciDisplay.value = round(Math.cos(toRad(val))); break;
            case "tan": sciDisplay.value = round(Math.tan(toRad(val))); break;

            case "sin-inv": sciDisplay.value = round(toDeg(Math.asin(val))); break;
            case "cos-inv": sciDisplay.value = round(toDeg(Math.acos(val))); break;
            case "tan-inv": sciDisplay.value = round(toDeg(Math.atan(val))); break;

            case "square": sciDisplay.value = val ** 2; break;
            case "cube": sciDisplay.value = val ** 3; break;
            case "sqrt": sciDisplay.value = Math.sqrt(val); break;

            case "ln": sciDisplay.value = round(Math.log(val)); break;
            case "log": sciDisplay.value = round(Math.log10(val)); break;
            case "exp": sciDisplay.value = round(Math.exp(val)); break;
            case "ten-power": sciDisplay.value = round(Math.pow(10, val)); break;

            case "factorial": sciDisplay.value = factorial(val); break;
            case "abs": sciDisplay.value = Math.abs(val); break;
            case "reciprocal": sciDisplay.value = round(1 / val); break;
            case "plus-minus": sciDisplay.value = -val; break;

            // Switch between DEG and RAD
            case "deg":
                isDeg = !isDeg;
                modeIndicator.textContent = isDeg ? "DEG" : "RAD";
                break;
        }
    }

    // Helper: convert degrees to radians
    function toRad(deg) {
        return isDeg ? (deg * Math.PI / 180) : deg;
    }

    // Helper: convert radians to degrees
    function toDeg(rad) {
        return isDeg ? (rad * 180 / Math.PI) : rad;
    }

    // Helper: factorial
    function factorial(n) {
        if (n < 0) return "Error";
        if (n === 0) return 1;
        let res = 1;
        for (let i = 1; i <= n; i++) res *= i;
        return res;
    }

    // Helper: round numbers
    function round(num) {
        return Math.round(num * 100000) / 100000;
    }

    // Add calculation to scientific history
    function addSciHistory(entry) {
        const item = document.createElement("p");
        item.textContent = entry;
        sciHistory.prepend(item);
    }

});
