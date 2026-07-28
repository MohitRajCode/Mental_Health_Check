import axios from "axios";

const API = axios.create({
    baseURL: "https://mental-health-check-1.onrender.com",
});

export default API;
