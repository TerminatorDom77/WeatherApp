let currentColumns = null;

async function fetchData(event){
    event.preventDefault();
    let message = document.querySelector("#message");
    let form = event.target;
    let formData = new FormData(form);
    form.disabled = true;
    message.textContent = "Currently fetching weather data... Please wait.";
    const response = await fetch("/fetch_data", {method: "POST", body: formData});
    const resultText = await response.text();
    if (response.ok){
        message.textContent = "Successfully fetched data";
        window.location.href = "/home";
    }else if (resultText == "data_not_found"){
        message.textContent = "Failed to fetch data. Please try again."
    }
    form.disabled = false;
}

async function displayData(event, column, extraColumn=null, filteredData=null){
    let message = document.querySelector("#message");
    let resultsBox = document.querySelector("#results");
    let statsTextBox = document.querySelector("#stats")
    let city = document.querySelector("#cities").value;
    if (!city){
        message.textContent = "Please select a city";
        return;
    }
    let button = event ? event.target : null;
    if (button) button.disabled = true;
    currentColumns = {column: column, extraColumn: extraColumn};
    const params = new URLSearchParams({column: column});
    if (extraColumn) params.append("column2", extraColumn);
    if (city) params.append("city", city);
    if (filteredData) params.append("filteredData", filteredData);
    message.textContent = "Currently displaying data please wait...";
    const response = await fetch("/display_data?" + params, {method: "POST"})
    if (!response.ok){
        message.textContent = "Error displaying data."
    }else {
        const data = await response.json();
        const statsText = data.stats_text;
        resultsBox.innerHTML = `<img src="data:image/png;base64,${data.img}" alt="graph">`;
        statsTextBox.textContent = statsText;
    }
    if (button) button.disabled = false;
    message.textContent = "";
}

async function calculateStats(column, event){
    const message = document.querySelector("#message");
    const stats_text_box = document.querySelector("#stats");
    let button = event.target;
    button.disabled = true;
    message.textContent = "Currently calculating statistics... Please wait.";
    const response = await fetch(
    "/calculate_stats?column=" + encodeURIComponent(column), {method: "POST"});    
    const result = await response.json();

    if (!response.ok){
        const errorText = await response.text();
        console.error("Server error:", errorText);
        message.textContent = "Error calculting statistics"
    }else {
        message.textContent = "Done!";
        stats_text_box.textContent = result.stats_text
    }
    button.disabled = false;
}

async function filterData(column, value, event){
    const message = document.querySelector("#message");
    const resultsBox = document.querySelector("#results");
    let button = event.target;
    button.disabled = true;
    message.textContent = "Currently filtering data... Please wait.";
    value = value.toLowerCase();
    const params = new URLSearchParams({filterCol: column, filterVal: value});
    const response = await fetch(("/filter_data?" + params));
    const html = await response.text();
    resultsBox.textContent = "Filtered Data:\n"
     if (!response.ok){
        message.textContent = "Error filtering data"
    }else {
        message.textContent = "Done!";
        resultsBox.innerHTML = html;
    }
    button.disabled = false;
}

async function getExtremeWeather(event){
    event.preventDefault();
    let form = event.target;
    let formData = new FormData(form);
    let city = document.querySelector("#cities").value;
    const message = document.querySelector("#message");
    if (!city){
        message.textContent = "Please select a city";
        return;
    }
    formData.append("city", city)
    let headers = {method: "POST", body: formData};
    form.disabled = true;
    message.textContent = "Fetching extreme weather data, please wait...";
    let result = await (await fetch("filter_data", headers)).json();
    let column = form["filter-column"].value;
    result.sort((a,b) => b[column] - a[column]);
    result = result.slice(0, 10)
    if (!Array.isArray(result) || result.length === 0) {
        return;
    }
    console.log(result);
    displayData(null, column, null, JSON.stringify(result)); // result is the filtered data
    form.disabled = false;
    message.textContent = "";
}

async function loadColumns(){
    const response = await fetch("/fetch_columns");
    const data = await response.json();
    const filteredSelectIds = ["cities", "filter-column", "comparison-type"];
    [...document.querySelectorAll("select")].filter(selectEl => !filteredSelectIds.includes(selectEl.id))
    .forEach(selectEl => {
        const defaultOption = document.createElement("option");
        defaultOption.value = "";
        defaultOption.textContent = "Select";
        selectEl.appendChild(defaultOption);
        data.columns.forEach(name => {
            if (!name.toLowerCase().includes("row") && !name.toLowerCase().includes("id")){
                const option = document.createElement("option");
                option.value = name;
                option.textContent = name;
                selectEl.appendChild(option);
            }
        });
    });
}

async function login(event){
    event.preventDefault();
    let form = event.target;
    let formData = new FormData(form);
    form.disabled = true;
    const headers = {method: "POST", body: formData}
    const response =  await fetch("/login", headers);
    if (response.redirected){
        window.location.href = response.url;
        return;
    }
    const responseText = await response.text();
    if (responseText == "wrong_username"){
        alert("Username is incorrect");
    }else if (responseText == "wrong_password"){
        alert("Password is incorrect");
    }
    form.disabled = false;
}

async function logout(){
    await fetch("/logout");
    window.location.href = "/";
}

async function loadCities(){
    const cities = await (await fetch("/load_cities")).json();
    const selectEl = document.querySelector("#cities");
    const defaultOption = document.createElement("option");
    defaultOption.value = "";
    defaultOption.textContent = "Select";
    selectEl.appendChild(defaultOption);
    cities.forEach(city => {
        const option = document.createElement("option");
        option.textContent = city;
        option.value = city;
        selectEl.appendChild(option);
    });
    selectEl.addEventListener("change", () => {
        if (!currentColumns){
            return;
        }
        displayData(null, currentColumns.column, currentColumns.extraColumn);
    });
}

/*async function buildPredictForm(columns){
    const predictFields = document.getElementById("predictFields");
    predictFields.innerHTML += columns.forEach(col => {
        `<div>
            <label for={${col}}>{${col}}</label>
            <input id={${col}} name={${col}}></input>
        </div>`
    });

}*/