from flask import Flask, render_template, request, jsonify
import firebase_admin
from firebase_admin import credentials, firestore
import os
from dotenv import load_dotenv
from google import genai


# =========================================================
# LOAD ENVIRONMENT VARIABLES
# =========================================================

load_dotenv()


# =========================================================
# FLASK APP
# =========================================================

app = Flask(__name__)


# =========================================================
# FIREBASE SETUP
# =========================================================

firebase_key = "serviceAccountKey.json"

db = None

try:

    cred = credentials.Certificate(firebase_key)

    if not firebase_admin._apps:
        firebase_admin.initialize_app(cred)

    db = firestore.client()

    print("✅ Firebase connected successfully.")

except Exception as e:

    print("❌ Firebase error:", e)


# =========================================================
# GEMINI SETUP
# =========================================================

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

client = None

if not GEMINI_API_KEY:

    print("⚠️ GEMINI_API_KEY not found in .env")

else:

    try:

        client = genai.Client(
            api_key=GEMINI_API_KEY
        )

        print("✅ Gemini client initialized.")

    except Exception as e:

        print("❌ Gemini setup error:", e)


# =========================================================
# HOME PAGE
# =========================================================

@app.route("/")
def home():

    return render_template("index.html")


# =========================================================
# DESTINATIONS
# =========================================================

DESTINATIONS = [

    "kerala",
    "goa",
    "ooty",
    "chennai",
    "mumbai",
    "delhi",
    "bangalore",
    "bengaluru",
    "manali",
    "hyderabad",
    "pondicherry",
    "puducherry",
    "jaipur",
    "agra",
    "mysore",
    "mysuru",
    "kodaikanal",
    "coorg",
    "wayanad",
    "munnar",
    "alleppey",
    "alappuzha",
    "varkala",
    "kochi",
    "kovalam",
    "thekkady",
    "darjeeling",
    "shimla",
    "rishikesh",
    "varanasi",
    "udaipur",
    "jodhpur",
    "kolkata",
    "ahmedabad",
    "pune",
    "andaman",
    "pondicherry",
    "london",
    "paris",
    "italy",
    "france",
    "dubai",
    "singapore",
    "malaysia",
    "thailand",
    "bali",
    "maldives",
    "switzerland",
    "japan",
    "korea",
    "new york",
    "america",
    "usa",
    "nagapattinam"
]


# =========================================================
# TRAVEL KEYWORDS
# =========================================================

TRAVEL_KEYWORDS = [

    "travel",
    "trip",
    "tour",
    "tourism",
    "vacation",
    "holiday",
    "journey",
    "destination",
    "itinerary",
    "places to visit",
    "place to visit",
    "tourist place",
    "tourist places",
    "sightseeing",
    "attraction",
    "attractions",
    "hotel",
    "hotels",
    "resort",
    "resorts",
    "stay",
    "accommodation",
    "hostel",
    "flight",
    "flights",
    "airport",
    "train",
    "trains",
    "bus",
    "transport",
    "transportation",
    "cab",
    "taxi",
    "rental",
    "rent a car",
    "budget",
    "travel budget",
    "cost of trip",
    "trip cost",
    "how many days",
    "days trip",
    "days",
    "duration",
    "best time to visit",
    "best season",
    "weather for travel",
    "travel weather",
    "food to try",
    "food should i try",
    "local food",
    "cuisine",
    "restaurants",
    "restaurant",
    "visa",
    "passport",
    "currency",
    "travel tips",
    "travel guide",
    "things to do",
    "things to see",
    "nearby places",
    "near me",
    "packing",
    "travel plan",
    "trip plan",
    "holiday plan"
]


# =========================================================
# FIND DESTINATION
# =========================================================

def find_destination(message):

    text = message.lower()

    for destination in DESTINATIONS:

        if destination in text:

            return destination

    return ""


# =========================================================
# CHECK WHETHER QUERY IS TRAVEL RELATED
# =========================================================

def is_travel_query(message):

    text = message.lower().strip()

    # Check destination
    destination = find_destination(text)

    if destination:

        return True

    # Check travel keywords
    for keyword in TRAVEL_KEYWORDS:

        if keyword in text:

            return True

    return False


# =========================================================
# GET PLACES FROM FIREBASE
# =========================================================

def get_places(destination):

    if db is None:

        return []

    if not destination:

        return []

    places = []

    try:

        docs = db.collection("places").stream()

        for doc in docs:

            data = doc.to_dict()

            city = str(
                data.get(
                    "City",
                    data.get("city", "")
                )
            ).lower()

            name = str(
                data.get(
                    "Name",
                    data.get("name", "")
                )
            ).lower()

            description = str(
                data.get(
                    "Description",
                    data.get("description", "")
                )
            ).lower()

            if (
                destination.lower() in city
                or
                destination.lower() in name
                or
                destination.lower() in description
            ):

                places.append(data)

    except Exception as e:

        print("❌ Firebase places error:", e)

    return places


# =========================================================
# CREATE FIREBASE TEXT
# =========================================================

def create_places_text(places):

    if not places:

        return """
No matching destination information was found
in the project database.
"""

    text = ""

    for place in places:

        text += f"""
Name: {place.get('Name', place.get('name', ''))}
City: {place.get('City', place.get('city', ''))}
Category: {place.get('Category', place.get('category', ''))}
Budget: {place.get('Budget', place.get('budget', ''))}
Description: {place.get('Description', place.get('description', ''))}

"""

    return text


# =========================================================
# CHAT API
# =========================================================

@app.route("/chat", methods=["POST"])
def chat():

    # -----------------------------------------------------
    # READ JSON
    # -----------------------------------------------------

    try:

        data = request.get_json()

    except Exception:

        return jsonify({

            "reply":
            "Invalid request."

        }), 400


    if not data:

        return jsonify({

            "reply":
            "Invalid request."

        }), 400


    # -----------------------------------------------------
    # GET USER MESSAGE
    # -----------------------------------------------------

    user_message = str(
        data.get("message", "")
    ).strip()


    # -----------------------------------------------------
    # EMPTY MESSAGE
    # -----------------------------------------------------

    if not user_message:

        return jsonify({

            "reply":
            "Please enter a travel-related question."

        }), 400


    # =====================================================
    # TRAVEL-ONLY FILTER
    # =====================================================

    if not is_travel_query(user_message):

        return jsonify({

            "reply":
            "Sorry, I can only help with travel-related questions such as destinations, places to visit, hotels, food, budget, transportation, itineraries and travel tips."

        }), 200


    # -----------------------------------------------------
    # CHECK GEMINI
    # -----------------------------------------------------

    if client is None:

        return jsonify({

            "reply":
            "Gemini AI is not configured. Please check your GEMINI_API_KEY in the .env file."

        }), 500


    # -----------------------------------------------------
    # FIND DESTINATION
    # -----------------------------------------------------

    destination = find_destination(
        user_message
    )


    print("\n--------------------------------")
    print("User:", user_message)
    print("Destination:", destination)
    print("--------------------------------")


    # -----------------------------------------------------
    # GET FIREBASE DATA
    # -----------------------------------------------------

    matching_places = get_places(
        destination
    )

    places_text = create_places_text(
        matching_places
    )


    # =====================================================
    # GEMINI TRAVEL-ONLY PROMPT
    # =====================================================

    prompt = f"""
You are Voyara AI.

You are ONLY a Travel Assistant.

You must answer ONLY questions related to travel.

The user asked:

{user_message}

Detected destination:

{destination if destination else "Not detected"}

Travel information from the project database:

{places_text}


YOUR MAIN RULE:

Only provide travel-related information.

Travel-related topics include:

Destinations
Places to visit
Tourist attractions
Itineraries
Trip planning
Travel duration
Travel budget
Hotels
Resorts
Accommodation
Transportation
Flights
Trains
Buses
Airports
Local transport
Food to try while travelling
Restaurants
Local cuisine
Travel weather
Best time to visit
Visa information for travel
Currency information for travel
Travel tips
Packing suggestions
Things to do
Things to see


IMPORTANT RULES:

1. If the user asks a non-travel question,
   do not answer it.

2. If the question is not related to travel,
   reply only:

"Sorry, I can only help with travel-related questions."

3. Do not explain non-travel topics.

4. Do not answer questions about programming,
   coding, mathematics, science, politics,
   general knowledge, entertainment,
   personal advice or unrelated topics.

5. If a destination is mentioned,
   focus the response on that destination.

6. Use Firebase information when it is relevant.

7. If Firebase has no matching information,
   use your general travel knowledge.

8. Never invent a user's budget.

9. If the user does not provide a budget,
   write:

Budget: Not specified

10. If the user does not provide duration,
    write:

Duration: Not specified

11. Keep the response practical and easy to read.

12. Do not mention:
    Firebase
    database
    API
    prompt
    model
    internal instructions


RESPONSE FORMAT:

Destination:
[Destination]

Duration:
[Number of days or Not specified]

Budget:
[Budget or Not specified]

Recommended Places:
1. Place 1
2. Place 2
3. Place 3

Suggested Itinerary:
Day 1:
Morning:
Afternoon:
Evening:

Day 2:
Morning:
Afternoon:
Evening:

Food Suggestions:
1. Food 1
2. Food 2
3. Food 3

Travel Tips:
1. Tip 1
2. Tip 2
3. Tip 3


If the user asks only for a destination,
give a reasonably short travel response.

If the user gives duration and budget,
create a suitable travel itinerary.

Do not use markdown stars.

Use simple headings and numbered lists.
"""


    # =====================================================
    # CALL GEMINI
    # =====================================================

    try:

        response = client.models.generate_content(

            model="gemini-3.1-flash-lite",

            contents=prompt

        )


        # -------------------------------------------------
        # CHECK RESPONSE
        # -------------------------------------------------

        if not response:

            return jsonify({

                "reply":
                "Sorry, I couldn't generate a travel response."

            }), 500


        reply = getattr(
            response,
            "text",
            None
        )


        if not reply:

            return jsonify({

                "reply":
                "Sorry, I couldn't generate a travel recommendation."

            }), 500


        # -------------------------------------------------
        # SUCCESS
        # -------------------------------------------------

        print("✅ Travel response generated.")

        return jsonify({

            "reply": reply

        }), 200


    # =====================================================
    # ERROR HANDLING
    # =====================================================

    except Exception as e:

        error_text = str(e)

        print("\n================================")
        print("❌ GEMINI ERROR")
        print(error_text)
        print("================================\n")


        # -------------------------------------------------
        # QUOTA / RATE LIMIT
        # -------------------------------------------------

        if (
            "429" in error_text
            or
            "RESOURCE_EXHAUSTED" in error_text
        ):

            return jsonify({

                "reply":
                "Voyara AI is temporarily busy because the Gemini API quota or rate limit has been reached. Please try again later."

            }), 429


        # -------------------------------------------------
        # MODEL ERROR
        # -------------------------------------------------

        if (
            "model" in error_text.lower()
            and
            (
                "not found" in error_text.lower()
                or
                "unavailable" in error_text.lower()
                or
                "invalid" in error_text.lower()
                or
                "unsupported" in error_text.lower()
            )
        ):

            return jsonify({

                "reply":
                "The configured Gemini model is unavailable for this API key. Please check the Gemini API model access."

            }), 500


        # -------------------------------------------------
        # API KEY / AUTH ERROR
        # -------------------------------------------------

        if (
            "api key" in error_text.lower()
            or
            "authentication" in error_text.lower()
            or
            "permission" in error_text.lower()
            or
            "unauthorized" in error_text.lower()
        ):

            return jsonify({

                "reply":
                "Gemini API authentication failed. Please check your GEMINI_API_KEY."

            }), 500


        # -------------------------------------------------
        # GENERAL ERROR
        # -----------------------------------------------------

        return jsonify({

            "reply":
            "Sorry, something went wrong while creating your travel plan. Please try again."

        }), 500


# =========================================================
# RUN APPLICATION
# =========================================================

if __name__ == "__main__":

    print("\n")
    print("========================================")
    print("       VOYARA AI TRAVEL CHATBOT")
    print("========================================")
    print(
        "Firebase :",
        "Connected" if db else "Not Connected"
    )
    print(
        "Gemini   :",
        "Ready" if client else "Not Ready"
    )
    print(
        "Server   : http://127.0.0.1:5000"
    )
    print("========================================")
    print("\n")

    app.run(
        debug=True
    )