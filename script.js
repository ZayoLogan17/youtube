const API = "http://3.144.146.141:8000";

let allVideos = [];


// =========================
// RENDER VIDEOS
// =========================

function renderVideos(videos) {

    const container =
        document.getElementById("videos");

    container.innerHTML = "";

    if(videos.length === 0){

        container.innerHTML =
            "<p>No videos found</p>";

        return;

    }

    videos.forEach(video => {

        const card =
            document.createElement("div");

        card.className = "card";

        card.innerHTML = `

            <img
            src="${video.thumbnail_url}"
            alt="${video.title}">

            <div class="info">

                <h3>${video.title || "Untitled"}</h3>

                <p>${video.description || ""}</p>

            </div>

        `;

        card.addEventListener("click", () => {

            window.location.href =
                `player.html?id=${video.id}`;

        });

        container.appendChild(card);

    });

}


// =========================
// LOAD VIDEOS
// =========================

async function loadVideos() {

    try {

        const response =
            await fetch(`${API}/videos`);

        allVideos =
            await response.json();

        renderVideos(allVideos);

    } catch (error) {

        console.error(
            "Error loading videos:",
            error
        );

    }

}


// =========================
// SEARCH
// =========================

function searchVideos(text) {

    const filtered =
        allVideos.filter(video => {

            const title =
                (video.title || "")
                .toLowerCase();

            const description =
                (video.description || "")
                .toLowerCase();

            return (

                title.includes(
                    text.toLowerCase()
                )

                ||

                description.includes(
                    text.toLowerCase()
                )

            );

        });

    renderVideos(filtered);

}


const searchInput =
    document.getElementById("searchInput");

if(searchInput){

    searchInput.addEventListener(
        "input",
        (e) => {

            searchVideos(e.target.value);

        }
    );

}


// =========================
// LOAD CATEGORIES
// =========================

async function loadCategories() {

    try {

        const response =
            await fetch(`${API}/categories`);

        const categories =
            await response.json();

        const container =
            document.getElementById("categories");

        if(!container) return;

        categories.forEach(category => {

            const button =
                document.createElement("button");

            button.textContent =
                category.name;

            button.className =
                "category-btn";

            button.onclick = () =>
                filterByCategory(category.id);

            container.appendChild(button);

        });

    } catch(error){

        console.error(
            "Error loading categories:",
            error
        );

    }

}


// =========================
// FILTER CATEGORY
// =========================

async function filterByCategory(categoryId){

    try{

        const response =
            await fetch(
                `${API}/categories/${categoryId}/videos`
            );

        const videos =
            await response.json();

        renderVideos(videos);

    } catch(error){

        console.error(
            "Error filtering videos:",
            error
        );

    }

}


// =========================
// UPLOAD VIDEO
// =========================

async function uploadVideo(file){

    try{

        const formData =
            new FormData();

        formData.append(
            "file",
            file
        );

        const response =
            await fetch(`${API}/upload`, {

                method: "POST",

                body: formData

            });

        const data =
            await response.json();

        return data.url;

    } catch(error){

        console.error(
            "Error uploading:",
            error
        );

    }

}


// =========================
// RANDOM VIDEOS
// =========================

async function loadRandomVideos(categoryId){

    try{

        const response =
            await fetch(
                `${API}/videos/random/${categoryId}`
            );

        const videos =
            await response.json();

        const container =
            document.getElementById(
                "recommended"
            );

        if(!container) return;

        container.innerHTML = "";

        videos.forEach(video => {

            const item =
                document.createElement("div");

            item.className =
                "recommended-card";

            item.innerHTML = `

                <img
                src="${video.thumbnail_url}">

                <p>${video.title}</p>

            `;

            item.onclick = () => {

                window.location.href =
                    `player.html?id=${video.id}`;

            };

            container.appendChild(item);

        });

    } catch(error){

        console.error(
            "Error loading recommendations:",
            error
        );

    }

}


// =========================
// SIDEBAR
// =========================

const sidebarItems =
    document.querySelectorAll(".sidebar p");

sidebarItems.forEach(item => {

    item.addEventListener("click", () => {

        const text =
            item.textContent.trim();

        if(text.includes("Home")){

            loadVideos();

        }

        if(text.includes("Trending")){

            const trending =
                [...allVideos].reverse();

            renderVideos(trending);

        }

        if(text.includes("Subscriptions")){

            alert(
                "Subscriptions coming soon"
            );

        }

        if(text.includes("Library")){

            alert(
                "Library coming soon"
            );

        }

        if(text.includes("History")){

            alert(
                "History coming soon"
            );

        }

    });

});




const user =
    JSON.parse(
        localStorage.getItem("user")
    );

if(user){

    const username =
        document.getElementById("username");

    if(username){

        username.textContent =
            `Hello, ${user.username}`;

    }

}




loadVideos();

loadCategories();