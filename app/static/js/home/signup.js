let originalAddress = "";
let editedAddress = "";

function toggleVerifyButton(input) {
const verifyBtn = document.getElementById('verifyBtn');
const verifiedIcon = document.getElementById('verifiedIcon');
const invalidIcon = document.getElementById('invalidIcon');
const createBtn = document.getElementById('createBtn');

verifiedIcon.classList.add('d-none');
invalidIcon.classList.add('d-none');
createBtn.disabled = true;

if (input.value.trim() !== "") {
    verifyBtn.classList.remove('d-none');
} else {
    verifyBtn.classList.add('d-none');
}
}

function checkVerifyMemberCount() {
const input = document.getElementById('roomInput').value.trim();
const verifyBtn = document.getElementById('verifyBtn');
const verifiedIcon = document.getElementById('verifiedIcon');
const invalidIcon = document.getElementById('invalidIcon');
const createBtn = document.getElementById('createBtn');

const normalized = input.replace(/\s+/g, '').toUpperCase();
const match = normalized.match(/^([ABC])-(\d{1,3})$/);

if (match) {
    verifyBtn.classList.add('d-none');
    verifiedIcon.classList.remove('d-none');
    invalidIcon.classList.add('d-none');
    createBtn.disabled = false;
} else {
    verifyBtn.classList.remove('d-none');
    verifiedIcon.classList.add('d-none');
    invalidIcon.classList.remove('d-none');
    createBtn.disabled = true;
}
}

function handleResidentChange(select) {
const type = select.value;
const residentFields = document.getElementById('residentFields');
const addressField = document.getElementById('addressField');
const createBtn = document.getElementById('createBtn');

if (type === "resident") {
    residentFields.classList.remove('d-none');
    addressField.classList.add('d-none');
    createBtn.disabled = true;
} else if (type === "outside") {
    residentFields.classList.add('d-none');
    addressField.classList.remove('d-none');
    createBtn.disabled = true;
    getLocation();
} else {
    residentFields.classList.add('d-none');
    addressField.classList.add('d-none');
    createBtn.disabled = true;
}
}

function getLocation() {
const addressInput = document.getElementById('addressInput');
const createBtn = document.getElementById('createBtn');

if (navigator.geolocation) {
    navigator.geolocation.getCurrentPosition(async function(position) {
    const lat = position.coords.latitude;
    const lon = position.coords.longitude;

    const response = await fetch(`https://nominatim.openstreetmap.org/reverse?lat=${lat}&lon=${lon}&format=json`);
    const data = await response.json();

    originalAddress = data.display_name || "Unable to fetch address";
    addressInput.value = originalAddress;
    document.getElementById("originalAddress").value = originalAddress;
    createBtn.disabled = false;
    }, function(error) {
    addressInput.value = "Location access denied.";
    createBtn.disabled = true;
    });
} else {
    addressInput.value = "Geolocation not supported.";
    createBtn.disabled = true;
}
}

function trackAddressChange() {
const addressInput = document.getElementById('addressInput');
if (addressInput.value !== originalAddress) {
    editedAddress = addressInput.value;
    document.getElementById("editedAddress").value = editedAddress;
}
}