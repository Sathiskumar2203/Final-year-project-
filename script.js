async function predict() {
    let inputs = {
        temperature: document.getElementById("temperature").value,
        pressure: document.getElementById("pressure").value,
        vibration: document.getElementById("vibration").value,
        humidity: document.getElementById("humidity").value,
        equipment: document.getElementById("equipment").value,
        location: document.getElementById("location").value
    };

    try {
        let response = await fetch("http://127.0.0.1:5000/predict", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(inputs)
        });

        let data = await response.json();

        if (data.error) {
            document.getElementById("result").innerHTML = `<span style="color: red;">Error: ${data.error}</span>`;
        } else {
            let color = data.status === "Failure" ? "red" : "green";
            document.getElementById("result").innerHTML = `<span style="color: ${color};">Status: ${data.status} | Risk Level: ${data.risk_level}</span>`;
        }
    } catch (error) {
        document.getElementById("result").innerHTML = `<span style="color: red;">Failed to connect to server.</span>`;
    }
}
