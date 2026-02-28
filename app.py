import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import json
import random
import requests
from geopy.geocoders import Nominatim
from geopy.distance import geodesic
import folium
from streamlit_folium import folium_static
from streamlit_js_eval import streamlit_js_eval
import requests
from geopy.geocoders import Nominatim
import joblib

model = joblib.load("maternal_ensemble_model.pkl")  # your trained model
# Page configuration
st.set_page_config(
    page_title="Maternal-Guard & Life-Link - GPS Edition",
    page_icon="🤰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
def get_theme_css():
    if st.session_state.theme == 'dark':
        return """
        <style>
            .stApp {
                background-color: #1e1e1e;
                color: white;
            }
            .main-header {
                background: linear-gradient(90deg, #4a5568 0%, #2d3748 100%);
                padding: 2rem;
                border-radius: 10px;
                color: white;
                text-align: center;
                margin-bottom: 2rem;
            }
            .hospital-card {
                background: #2d3748;
                padding: 1.5rem;
                border-radius: 15px;
                box-shadow: 0 4px 15px rgba(0,0,0,0.3);
                margin-bottom: 1rem;
                border-left: 5px solid #667eea;
                color: white;
                transition: all 0.3s ease;
                cursor: pointer;
            }
            .hospital-card:hover {
                transform: translateY(-2px);
                box-shadow: 0 8px 25px rgba(102, 126, 234, 0.3);
                border-left: 5px solid #9f7aea;
            }
            .doctor-card {
                background: #374151;
                padding: 1rem;
                border-radius: 10px;
                margin-bottom: 0.5rem;
                border-left: 3px solid #10b981;
            }
            .metric-card {
                background: linear-gradient(135deg, #4a5568 0%, #2d3748 100%);
                color: white;
                padding: 1.5rem;
                border-radius: 10px;
                text-align: center;
            }
            .gps-button {
                background: linear-gradient(45deg, #10b981, #059669);
                color: white;
                padding: 1rem 2rem;
                border-radius: 10px;
                border: none;
                font-weight: bold;
                cursor: pointer;
                transition: all 0.3s ease;
            }
            .gps-button:hover {
                transform: scale(1.05);
                box-shadow: 0 5px 15px rgba(16, 185, 129, 0.3);
            }
            .emergency-pulse {
                animation: pulse 2s infinite;
            }
            @keyframes pulse {
                0% { opacity: 1; }
                50% { opacity: 0.7; }
                100% { opacity: 1; }
            }
        </style>
        """
    else:
        return """
        <style>
            .main-header {
                background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
                padding: 2rem;
                border-radius: 10px;
                color: white;
                text-align: center;
                margin-bottom: 2rem;
            }
            .hospital-card {
                background: white;
                padding: 1.5rem;
                border-radius: 15px;
                box-shadow: 0 4px 15px rgba(0,0,0,0.1);
                margin-bottom: 1rem;
                border-left: 5px solid #667eea;
                transition: all 0.3s ease;
                cursor: pointer;
            }
            .hospital-card:hover {
                transform: translateY(-2px);
                box-shadow: 0 8px 25px rgba(102, 126, 234, 0.2);
                border-left: 5px solid #9f7aea;
            }
            .doctor-card {
                background: white;
                padding: 1rem;
                border-radius: 10px;
                margin-bottom: 0.5rem;
                border-left: 3px solid #10b981;
            }
            .metric-card {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 1.5rem;
                border-radius: 10px;
                text-align: center;
            }
            .gps-button {
                background: linear-gradient(45deg, #10b981, #059669);
                color: white;
                padding: 1rem 2rem;
                border-radius: 10px;
                border: none;
                font-weight: bold;
                cursor: pointer;
                transition: all 0.3s ease;
            }
            .gps-button:hover {
                transform: scale(1.05);
                box-shadow: 0 5px 15px rgba(16, 185, 129, 0.3);
            }
            .emergency-pulse {
                animation: pulse 2s infinite;
            }
            @keyframes pulse {
                0% { opacity: 1; }
                50% { opacity: 0.7; }
                100% { opacity: 1; }
            }
        </style>
        """

# Initialize session state
if 'page' not in st.session_state:
    st.session_state.page = 'gps_home'
if 'theme' not in st.session_state:
    st.session_state.theme = 'dark'
if 'user_location' not in st.session_state:
    st.session_state.user_location = None
if 'selected_hospital' not in st.session_state:
    st.session_state.selected_hospital = None
if 'nearby_hospitals' not in st.session_state:
    st.session_state.nearby_hospitals = []

# Mock hospital data with realistic information
def generate_hospital_data():
    hospitals = [
        {
            'id': 'H001',
            'name': 'City General Hospital',
            'address': '123 Main Street, Downtown',
            'lat': 13.0878,
            'lon': 80.2785,
            'phone': '+1-555-0123',
            'emergency_services': True,
            'maternal_care': True,
            'blood_bank': True,
            'rating': 4.5,
            'website': 'https://citygeneral.example.com',
            'doctors': [
                {'name': 'Praveen Kumar', 'specialization': 'Obstetrics & Gynecology', 'experience': '15 years', 'rating': 4.8, 'available': True, 'phone': '+1-555-0124'},
                {'name': 'Dr. Michael Chen', 'specialization': 'Maternal-Fetal Medicine', 'experience': '12 years', 'rating': 4.9, 'available': True, 'phone': '+1-555-0125'},
                {'name': 'Dr. Emily Davis', 'specialization': 'Anesthesiology', 'experience': '10 years', 'rating': 4.6, 'available': False, 'phone': '+1-555-0126'},
                {'name': 'Dr. Robert Wilson', 'specialization': 'Neonatology', 'experience': '8 years', 'rating': 4.7, 'available': True, 'phone': '+1-555-0127'}
            ]
        },
        {
            'id': 'H002',
            'name': 'St. Mary\'s Medical Center',
            'address': '456 Oak Avenue, Westside',
            'lat': 40.7580,
            'lon': -73.9855,
            'phone': '+1-555-0130',
            'emergency_services': True,
            'maternal_care': True,
            'blood_bank': True,
            'rating': 4.7,
            'website': 'https://stmarys.example.com',
            'doctors': [
                {'name': 'Dr. Lisa Anderson', 'specialization': 'Obstetrics & Gynecology', 'experience': '18 years', 'rating': 4.9, 'available': True, 'phone': '+1-555-0131'},
                {'name': 'Dr. James Taylor', 'specialization': 'High-Risk Pregnancy', 'experience': '20 years', 'rating': 4.8, 'available': True, 'phone': '+1-555-0132'},
                {'name': 'Dr. Maria Garcia', 'specialization': 'Pediatrics', 'experience': '14 years', 'rating': 4.7, 'available': True, 'phone': '+1-555-0133'}
            ]
        },
        {
            'id': 'H003',
            'name': 'Riverside Community Hospital',
            'address': '789 River Road, North District',
            'lat': 9.9399,
            'lon': 76.2602,
            'phone': '+1-555-0140',
            'emergency_services': True,
            'maternal_care': True,
            'blood_bank': False,
            'rating': 4.3,
            'website': 'https://riverside.example.com',
            'doctors': [
                {'name': 'Dr. Jennifer Brown', 'specialization': 'Obstetrics & Gynecology', 'experience': '11 years', 'rating': 4.5, 'available': True, 'phone': '+1-555-0141'},
                {'name': 'Dr. David Martinez', 'specialization': 'Emergency Medicine', 'experience': '9 years', 'rating': 4.4, 'available': True, 'phone': '+1-555-0142'}
            ]
        },
        {
            'id': 'H004',
            'name': 'University Medical Center',
            'address': '321 College Avenue, University District',
            'lat': 40.7282,
            'lon': -73.9942,
            'phone': '+1-555-0150',
            'emergency_services': True,
            'maternal_care': True,
            'blood_bank': True,
            'rating': 4.8,
            'website': 'https://universitymed.example.com',
            'doctors': [
                {'name': 'Dr. Patricia White', 'specialization': 'Maternal-Fetal Medicine', 'experience': '22 years', 'rating': 4.9, 'available': True, 'phone': '+1-555-0151'},
                {'name': 'Dr. Christopher Lee', 'specialization': 'Obstetrics & Gynecology', 'experience': '16 years', 'rating': 4.7, 'available': False, 'phone': '+1-555-0152'},
                {'name': 'Dr. Nancy Thompson', 'specialization': 'Genetic Counseling', 'experience': '13 years', 'rating': 4.8, 'available': True, 'phone': '+1-555-0153'},
                {'name': 'Dr. Kevin Harris', 'specialization': 'Reproductive Endocrinology', 'experience': '19 years', 'rating': 4.9, 'available': True, 'phone': '+1-555-0154'}
            ]
        },
        {
            'id': 'H005',
            'name': 'Memorial Women\'s Hospital',
            'address': '555 Health Park Drive, Medical District',
            'lat': 9.9399,
            'lon': 76.2602,
            'phone': '+1-555-0160',
            'emergency_services': True,
            'maternal_care': True,
            'blood_bank': True,
            'rating': 4.9,
            'website': 'https://memorialwomens.example.com',
            'doctors': [
                {'name': 'Dr. Barbara Clark', 'specialization': 'Obstetrics & Gynecology', 'experience': '25 years', 'rating': 5.0, 'available': True, 'phone': '+1-555-0161'},
                {'name': 'Dr. Susan Lewis', 'specialization': 'High-Risk Pregnancy', 'experience': '21 years', 'rating': 4.9, 'available': True, 'phone': '+1-555-0162'},
                {'name': 'Dr. Dorothy Walker', 'specialization': 'Midwifery', 'experience': '17 years', 'rating': 4.8, 'available': True, 'phone': '+1-555-0163'},
                {'name': 'Dr. Amanda Hall', 'specialization': 'Lactation Consulting', 'experience': '12 years', 'rating': 4.7, 'available': True, 'phone': '+1-555-0164'}
            ]
        }
    ]
    return hospitals

def get_user_location():
    # Try browser GPS first
    try:
        loc = streamlit_js_eval(
            js_expressions="""
            new Promise((resolve) => {
                navigator.geolocation.getCurrentPosition(
                    (pos) => resolve(pos.coords),
                    (err) => resolve(null),
                    {enableHighAccuracy: true, timeout: 8000}
                );
            })
            """,
            key="geo_location"
        )

        if loc:
            latitude = loc["latitude"]
            longitude = loc["longitude"]

            geolocator = Nominatim(user_agent="maternal_guard_app")
            address = geolocator.reverse(f"{latitude}, {longitude}")

            return {
                "lat": latitude,
                "lon": longitude,
                "address": address.address if address else "Unknown location"
            }

    except:
        pass

    # 🔁 FALLBACK: IP based location (always works)
    try:
        data = requests.get("https://ipinfo.io/json").json()
        lat, lon = map(float, data["loc"].split(","))

        return {
            "lat": lat,
            "lon": lon,
            "address": f"{data['city']}, {data['region']}, {data['country']} (IP based)"
        }
    except:
        return {
            "lat": 40.7589,
            "lon": -73.9851,
            "address": "Demo Location (GPS not available)"
        }

def calculate_distance(user_lat, user_lon, hospital_lat, hospital_lon):
    """Calculate distance between user and hospital"""
    return geodesic((user_lat, user_lon), (hospital_lat, hospital_lon)).kilometers

def find_nearby_hospitals(user_location, hospitals, max_distance=50):
    if user_location is None:
        return []

    if "lat" not in user_location or "lon" not in user_location:
        return []

    nearby = []

    for hospital in hospitals:
        distance = calculate_distance(
            user_location["lat"],
            user_location["lon"],
            hospital["lat"],
            hospital["lon"]
        )

        if distance <= max_distance:
            hospital_copy = hospital.copy()
            hospital_copy["distance"] = distance
            nearby.append(hospital_copy)

    nearby.sort(key=lambda x: x["distance"])
    return nearby

def create_map(user_location, hospitals):
    """Create interactive map with user location and hospitals"""
    # Create map centered on user location
    m = folium.Map(
        location=[user_location['lat'], user_location['lon']],
        zoom_start=13,
        tiles='OpenStreetMap'
    )
    
    # Add user marker
    folium.Marker(
        location=[user_location['lat'], user_location['lon']],
        popup='Your Location',
        icon=folium.Icon(color='blue', icon='user', prefix='fa')
    ).add_to(m)
    
    # Add hospital markers
    for hospital in hospitals:
        popup_content = f"""
        <b>{hospital['name']}</b><br>
        {hospital['address']}<br>
        Distance: {hospital['distance']:.1f} km<br>
        Rating: ⭐ {hospital['rating']}<br>
        Emergency: {'✅' if hospital['emergency_services'] else '❌'}<br>
        Maternal Care: {'✅' if hospital['maternal_care'] else '❌'}<br>
        Blood Bank: {'✅' if hospital['blood_bank'] else '❌'}
        """
        
        color = 'green' if hospital['maternal_care'] and hospital['emergency_services'] else 'orange'
        
        folium.Marker(
            location=[hospital['lat'], hospital['lon']],
            popup=popup_content,
            icon=folium.Icon(color=color, icon='hospital', prefix='fa')
        ).add_to(m)
    
    return m

# Navigation
def navigation():
    # Theme toggle in sidebar
    with st.sidebar:
        st.title("🎨 Theme Settings")
        
        # Theme toggle
        current_theme = st.session_state.theme
        if st.button(f"🌙 {'Light' if current_theme == 'dark' else 'Dark'} Mode", 
                    key="theme_toggle", use_container_width=True):
            st.session_state.theme = 'light' if current_theme == 'dark' else 'dark'
            st.rerun()
        
        st.markdown("---")
        st.title("🧭 Navigation")
        
        # GPS Status
        if st.session_state.user_location:
            st.success("📍 GPS Location Active")
            st.info(f"📍 {st.session_state.user_location['address']}")
        else:
            st.warning("📍 GPS Not Active")
    
    col1, col2, col3, col4 = st.columns([1, 1, 1, 1])
    
    with col1:
        if st.button("🏠 GPS Home", key="nav_home", use_container_width=True):
            st.session_state.page = 'gps_home'
    
    with col2:
        if st.button("🗺️ Hospital Map", key="nav_map", use_container_width=True):
            st.session_state.page = 'hospital_map'
    
    with col3:
        if st.button("🏥 Hospital List", key="nav_list", use_container_width=True):
            st.session_state.page = 'hospital_list'
    
    with col4:
        if st.button("🆘 Emergency", key="nav_emergency", use_container_width=True):
            st.session_state.page = 'emergency'

# GPS Home Page
def gps_home_page():
    st.markdown("""
    <div class="main-header">
        <h1>🤰 Maternal-Guard & Life-Link - GPS Edition</h1>
        <p>AI-Driven Maternal Care with Real-time Hospital Location Services</p>
        <p><em>Find the nearest maternal care facilities instantly</em></p>
    </div>
    """, unsafe_allow_html=True)
    
    # GPS Location Section
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📍 Your Location")
        
        if st.button("📍 Get My Current Location", key="get_location", use_container_width=True):
            with st.spinner('🔍 Detecting your location...'):
                location = get_user_location()

                if location is not None:
                    st.session_state.user_location = location

                    hospitals = generate_hospital_data()

                    st.session_state.nearby_hospitals = find_nearby_hospitals(
                        location,
                        hospitals
                    )

                    st.success("✅ Location detected successfully!")
                    st.rerun()
                else:
                    st.error("❌ Unable to detect location. Please allow GPS permission in your browser.")
        
        if st.session_state.user_location:
            st.info(f"📍 **Current Location:** {st.session_state.user_location['address']}")
            st.info(f"🌍 **Coordinates:** {st.session_state.user_location['lat']:.4f}, {st.session_state.user_location['lon']:.4f}")

        st.subheader("🩺 Enter Health Details for Risk Prediction")
        with st.form("health_form"):
                age = st.number_input("Age", min_value=15, max_value=70, step=1)
                systolic_bp = st.number_input("Systolic Blood Pressure (mmHg)", min_value=50, max_value=250)
                diastolic_bp = st.number_input("Diastolic Blood Pressure (mmHg)", min_value=30, max_value=150)
                blood_sugar = st.number_input("Blood Sugar Level (mg/dL)", min_value=1, max_value=10)
                body_temp = st.number_input("Body Temperature (°F)", min_value=90.0, max_value=105.0, step=0.1)
                heart_rate = st.number_input("Heart Rate (bpm)", min_value=30, max_value=200)
                


                submit = st.form_submit_button("🔍 Predict Maternal Health Risk")

        if submit:
                try:
                    # Feature Engineering (MUST MATCH TRAINING)
                    pulse_pressure = systolic_bp - diastolic_bp
                    mean_arterial_pressure = (2 * diastolic_bp + systolic_bp) / 3
                    bs_per_age = blood_sugar / age if age != 0 else 0

                    # Create full 9-feature input
                    input_data = np.array([[
                        age,
                        systolic_bp,
                        diastolic_bp,
                        blood_sugar,
                        body_temp,
                        heart_rate,
                        pulse_pressure,
                        mean_arterial_pressure,
                        bs_per_age
                    ]])

                    prediction = model.predict(input_data)[0]

                    st.success("✅ Prediction Completed")

                    if prediction == 0:
                        st.info("🟢 Low Risk")
                    elif prediction == 1:
                        st.warning("🟡 Medium Risk")
                    else:
                        st.error("🔴 High Risk")

                        # Auto go to emergency page if high risk
                        # st.session_state.page = 'emergency'
                        # st.warning("Redirecting to Emergency Page...")
                        # st.rerun()

                except Exception as e:
                    st.error(f"Prediction Error: {e}")

                # st.success("✅ Prediction Completed")

                # if prediction == 0:
                #     st.info("🟢 Low Risk")
                # elif prediction == 1:
                #     st.warning("🟡 Medium Risk")
                # else:
                #     st.error("🔴 High Risk")

                # # Auto go to emergency page if high risk
                # if prediction == 2:
                #     st.session_state.page = 'emergency'
                #     st.warning("Redirecting to Emergency Page...")
                #     st.rerun()

            # Nearby hospitals summary
        nearby_count = len(st.session_state.nearby_hospitals)
        maternal_care_count = len([h for h in st.session_state.nearby_hospitals if h['maternal_care']])
            
        col_a, col_b, col_c = st.columns(3)
        with col_a:
                st.metric("Nearby Hospitals", nearby_count)
        with col_b:
                st.metric("Maternal Care Centers", maternal_care_count)
        with col_c:
                if st.session_state.nearby_hospitals:
                    closest = st.session_state.nearby_hospitals[0]
                    st.metric("Closest Hospital", f"{closest['distance']:.1f} km")
    
    with col2:
        st.subheader("🚨 Quick Actions")
        
        if st.button("🆘 EMERGENCY SOS", key="emergency_sos", use_container_width=True):
            st.session_state.page = 'emergency'
            st.rerun()
        
        if st.button("🏥 Find Hospitals", key="find_hospitals", use_container_width=True):
            if st.session_state.user_location:
                st.session_state.page = 'hospital_map'
                st.rerun()
            else:
                st.warning("Please enable GPS first!")
        
        if st.button("📞 Emergency Hotline", key="hotline", use_container_width=True):
            st.info("📞 Emergency Hotline: 1800-MOM-HELP")
    
    # Features Section
    if st.session_state.user_location and st.session_state.nearby_hospitals:
        st.subheader("🌟 Nearby Hospitals")
        
        # Show top 3 nearest hospitals
        top_hospitals = st.session_state.nearby_hospitals[:3]
        
        for i, hospital in enumerate(top_hospitals, 1):
            with st.container():
                st.markdown(f"""
                <div class="hospital-card" onclick="window.location.href='#hospital-{hospital['id']}'">
                    <h3>🏥 {i}. {hospital['name']}</h3>
                    <p>📍 {hospital['address']}</p>
                    <p>📏 Distance: <strong>{hospital['distance']:.1f} km</strong></p>
                    <p>⭐ Rating: {hospital['rating']}/5.0</p>
                    <p>📞 {hospital['phone']}</p>
                    <p>
                        🚨 Emergency: {'✅' if hospital['emergency_services'] else '❌'} |
                        🤰 Maternal Care: {'✅' if hospital['maternal_care'] else '❌'} |
                        🩸 Blood Bank: {'✅' if hospital['blood_bank'] else '❌'}
                    </p>
                </div>
                """, unsafe_allow_html=True)
                
                if st.button(f"View Details →", key=f"view_{hospital['id']}"):
                    st.session_state.selected_hospital = hospital
                    st.session_state.page = 'hospital_details'
                    st.rerun()

# Hospital Map Page
def hospital_map_page():
    st.markdown("""
    <div class="main-header">
        <h1>🗺️ Interactive Hospital Map</h1>
        <p>Find maternal care facilities near your location</p>
    </div>
    """, unsafe_allow_html=True)
    
    if not st.session_state.user_location:
        st.warning("📍 Please enable GPS to view the hospital map")
        return
    
    # Filter controls
    with st.sidebar:
        st.subheader("🔍 Filters")
        
        max_distance = st.slider("Max Distance (km)", 1, 50, 25)
        show_emergency_only = st.checkbox("Emergency Services Only", False)
        show_maternal_only = st.checkbox("Maternal Care Only", True)
        show_blood_bank = st.checkbox("Has Blood Bank", False)
    
    # Filter hospitals
    filtered_hospitals = find_nearby_hospitals(
        st.session_state.user_location, 
        generate_hospital_data(), 
        max_distance
    )
    
    if show_emergency_only:
        filtered_hospitals = [h for h in filtered_hospitals if h['emergency_services']]
    
    if show_maternal_only:
        filtered_hospitals = [h for h in filtered_hospitals if h['maternal_care']]
    
    if show_blood_bank:
        filtered_hospitals = [h for h in filtered_hospitals if h['blood_bank']]
    
    # Create and display map
    st.subheader(f"📍 {len(filtered_hospitals)} Hospitals Found")
    
    if filtered_hospitals:
        hospital_map = create_map(st.session_state.user_location, filtered_hospitals)
        folium_static(hospital_map, width=700, height=500)
        
        # Hospital list below map
        st.subheader("📋 Hospital List")
        
        for hospital in filtered_hospitals:
            with st.expander(f"🏥 {hospital['name']} ({hospital['distance']:.1f} km)"):
                col_a, col_b = st.columns(2)
                
                with col_a:
                    st.write(f"📍 **Address:** {hospital['address']}")
                    st.write(f"📞 **Phone:** {hospital['phone']}")
                    st.write(f"⭐ **Rating:** {hospital['rating']}/5.0")
                    st.write(f"🌐 **Website:** {hospital['website']}")
                
                with col_b:
                    st.write(f"🚨 **Emergency:** {'✅' if hospital['emergency_services'] else '❌'}")
                    st.write(f"🤰 **Maternal Care:** {'✅' if hospital['maternal_care'] else '❌'}")
                    st.write(f"🩸 **Blood Bank:** {'✅' if hospital['blood_bank'] else '❌'}")
                    st.write(f"👥 **Doctors:** {len(hospital['doctors'])} available")
                
                if st.button(f"View Hospital Details →", key=f"map_view_{hospital['id']}"):
                    st.session_state.selected_hospital = hospital
                    st.session_state.page = 'hospital_details'
                    st.rerun()
    else:
        st.warning("No hospitals found matching your criteria. Try adjusting the filters.")

# Hospital List Page
def hospital_list_page():
    st.markdown("""
    <div class="main-header">
        <h1>🏥 Hospital Directory</h1>
        <p>Comprehensive list of maternal care facilities</p>
    </div>
    """, unsafe_allow_html=True)
    
    if not st.session_state.user_location:
        st.warning("📍 Please enable GPS to view nearby hospitals")
        return
    
    hospitals = st.session_state.nearby_hospitals
    
    # Sort options
    with st.sidebar:
        st.subheader("📊 Sort Options")
        sort_by = st.selectbox("Sort by:", ["Distance", "Rating", "Name"])
        
        if sort_by == "Distance":
            hospitals.sort(key=lambda x: x['distance'])
        elif sort_by == "Rating":
            hospitals.sort(key=lambda x: x['rating'], reverse=True)
        else:
            hospitals.sort(key=lambda x: x['name'])
    
    st.subheader(f"📋 {len(hospitals)} Hospitals Found")
    
    for i, hospital in enumerate(hospitals, 1):
        st.markdown(f"""
        <div class="hospital-card">
            <h3>🏥 {i}. {hospital['name']}</h3>
            <p>📍 {hospital['address']}</p>
            <p>📏 Distance: <strong>{hospital['distance']:.1f} km</strong></p>
            <p>⭐ Rating: {hospital['rating']}/5.0</p>
            <p>📞 {hospital['phone']}</p>
            <p>🌐 {hospital['website']}</p>
            <p>
                🚨 Emergency: {'✅' if hospital['emergency_services'] else '❌'} |
                🤰 Maternal Care: {'✅' if hospital['maternal_care'] else '❌'} |
                🩸 Blood Bank: {'✅' if hospital['blood_bank'] else '❌'}
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        col_a, col_b, col_c = st.columns(3)
        
        with col_a:
            if st.button(f"📋 View Details", key=f"list_details_{hospital['id']}"):
                st.session_state.selected_hospital = hospital
                st.session_state.page = 'hospital_details'
                st.rerun()
        
        with col_b:
            if st.button(f"🗺️ Show on Map", key=f"list_map_{hospital['id']}"):
                st.session_state.selected_hospital = hospital
                st.session_state.page = 'hospital_map'
                st.rerun()
        
        with col_c:
            if st.button(f"📞 Call Hospital", key=f"list_call_{hospital['id']}"):
                st.info(f"📞 Call: {hospital['phone']}")

# Hospital Details Page
def hospital_details_page():
    hospital = st.session_state.selected_hospital
    
    if not hospital:
        st.error("Hospital not found")
        st.session_state.page = 'gps_home'
        st.rerun()
        return
    
    st.markdown(f"""
    <div class="main-header">
        <h1>🏥 {hospital['name']}</h1>
        <p>Complete hospital information and medical staff details</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Hospital Information
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📋 Hospital Information")
        
        st.markdown(f"""
        <div class="hospital-card">
            <h3>🏥 {hospital['name']}</h3>
            <p>📍 **Address:** {hospital['address']}</p>
            <p>📞 **Phone:** {hospital['phone']}</p>
            <p>🌐 **Website:** <a href="{hospital['website']}" target="_blank">{hospital['website']}</a></p>
            <p>📏 **Distance from you:** {hospital['distance']:.1f} km</p>
            <p>⭐ **Rating:** {hospital['rating']}/5.0</p>
            
            <h4>🏥 Services Available:</h4>
            <p>
                🚨 Emergency Services: {'✅ Available' if hospital['emergency_services'] else '❌ Not Available'}<br>
                🤰 Maternal Care: {'✅ Available' if hospital['maternal_care'] else '❌ Not Available'}<br>
                🩸 Blood Bank: {'✅ Available' if hospital['blood_bank'] else '❌ Not Available'}
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        # Action buttons
        col_a, col_b, col_c = st.columns(3)
        
        with col_a:
            if st.button("📞 Call Now", key="details_call", use_container_width=True):
                st.info(f"📞 Call: {hospital['phone']}")
        
        with col_b:
            if st.button("🌐 Visit Website", key="details_website", use_container_width=True):
                st.info(f"🌐 Visit: {hospital['website']}")
        
        with col_c:
            if st.button("🗺️ Get Directions", key="details_directions", use_container_width=True):
                st.info("📍 Opening maps app for directions...")
    
    with col2:
        st.subheader("📊 Quick Stats")
        
        available_doctors = len([d for d in hospital['doctors'] if d['available']])
        avg_rating = sum(d['rating'] for d in hospital['doctors']) / len(hospital['doctors'])
        
        st.metric("Total Doctors", len(hospital['doctors']))
        st.metric("Available Now", available_doctors)
        st.metric("Avg Doctor Rating", f"{avg_rating:.1f}/5.0")
        st.metric("Distance", f"{hospital['distance']:.1f} km")
        
        # Emergency button
        if hospital['emergency_services']:
            st.markdown("---")
            if st.button("🆘 EMERGENCY", key="details_emergency", use_container_width=True):
                st.session_state.page = 'emergency'
                st.rerun()
    
    # Doctors Section
    st.markdown("---")
    st.subheader(f"👥 Medical Staff ({len(hospital['doctors'])} doctors)")
    
    # Filter doctors
    with st.sidebar:
        st.subheader("🔍 Doctor Filters")
        show_available_only = st.checkbox("Available Only", True)
        specialization_filter = st.selectbox("Specialization", ["All", "Obstetrics & Gynecology", "Maternal-Fetal Medicine", "High-Risk Pregnancy", "Anesthesiology", "Neonatology", "Pediatrics", "Genetic Counseling", "Reproductive Endocrinology", "Midwifery", "Lactation Consulting", "Emergency Medicine"])
    
    filtered_doctors = hospital['doctors']
    
    if show_available_only:
        filtered_doctors = [d for d in filtered_doctors if d['available']]
    
    if specialization_filter != "All":
        filtered_doctors = [d for d in filtered_doctors if d['specialization'] == specialization_filter]
    
    if filtered_doctors:
        for i, doctor in enumerate(filtered_doctors, 1):
            availability_status = "✅ Available" if doctor['available'] else "❌ Unavailable"
            availability_color = "green" if doctor['available'] else "red"
            
            st.markdown(f"""
            <div class="doctor-card">
                <h4>👨‍⚕️ {i}. Dr. {doctor['name']}</h4>
                <p>🏥 **Specialization:** {doctor['specialization']}</p>
                <p>💼 **Experience:** {doctor['experience']}</p>
                <p>⭐ **Rating:** {doctor['rating']}/5.0</p>
                <p>📞 **Phone:** {doctor['phone']}</p>
                <p>🟢 **Status:** <span style="color: {availability_color}; font-weight: bold;">{availability_status}</span></p>
            </div>
            """, unsafe_allow_html=True)
            
            col_a, col_b = st.columns(2)
            
            with col_a:
                if doctor['available']:
                    if st.button(f"📞 Book Appointment", key=f"book_{doctor['name']}"):
                        st.success(f"📞 Appointment request sent to Dr. {doctor['name']}")
                else:
                    st.button("📞 Book Appointment", key=f"book_unavail_{doctor['name']}", disabled=True)
            
            with col_b:
                if st.button(f"📋 View Profile", key=f"profile_{doctor['name']}"):
                    with st.expander(f"👨‍⚕️ Dr. {doctor['name']} - Full Profile", expanded=True):
                        st.write(f"**Name:** Dr. {doctor['name']}")
                        st.write(f"**Specialization:** {doctor['specialization']}")
                        st.write(f"**Experience:** {doctor['experience']}")
                        st.write(f"**Rating:** {doctor['rating']}/5.0")
                        st.write(f"**Phone:** {doctor['phone']}")
                        st.write(f"**Availability:** {'Available' if doctor['available'] else 'Currently Unavailable'}")
                        
                        # Mock additional details
                        st.write("**Education:**")
                        st.write("- MD from Harvard Medical School")
                        st.write("- Residency at Massachusetts General Hospital")
                        st.write("- Fellowship in Maternal-Fetal Medicine")
                        
                        st.write("**Areas of Expertise:**")
                        if "Maternal-Fetal" in doctor['specialization']:
                            st.write("- High-risk pregnancy management")
                            st.write("- Fetal ultrasound and diagnostics")
                            st.write("- Genetic counseling")
                        elif "Obstetrics" in doctor['specialization']:
                            st.write("- Prenatal care")
                            st.write("- Labor and delivery")
                            st.write("- Postpartum care")
                        elif "Neonatology" in doctor['specialization']:
                            st.write("- Newborn intensive care")
                            st.write("- Premature infant care")
                            st.write("- Neonatal surgery")
                        
                        st.write("**Languages:** English, Spanish, French")
                        st.write("**Hospital Affiliations:** Current hospital only")
    else:
        st.warning("No doctors found matching your criteria.")

# Emergency Page
def emergency_page():
    st.markdown("""
    <div class="main-header emergency-pulse">
        <h1>🆘 EMERGENCY RESPONSE</h1>
        <p>Immediate assistance for maternal health emergencies</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Emergency alert
    st.error("🚨 EMERGENCY MODE ACTIVATED 🚨")
    st.warning("This is for real medical emergencies only")
    
    if not st.session_state.user_location:
        st.error("📍 Please enable GPS to find nearest emergency facilities")
        return
    
    # Find nearest emergency hospital
    emergency_hospitals = [h for h in st.session_state.nearby_hospitals if h['emergency_services'] and h['maternal_care']]
    
    if emergency_hospitals:
        nearest = emergency_hospitals[0]
        
        st.subheader("🏥 Nearest Emergency Hospital")
        
        st.markdown(f"""
        <div class="hospital-card" style="border-left: 5px solid #dc3545;">
            <h3>🚨 {nearest['name']}</h3>
            <p>📍 {nearest['address']}</p>
            <p>📏 Distance: <strong>{nearest['distance']:.1f} km</strong></p>
            <p>📞 **EMERGENCY:** {nearest['phone']}</p>
            <p>🚗 **Estimated Time:** {max(5, int(nearest['distance'] * 3))} minutes</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Emergency actions
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📞 Call Emergency", key="emergency_call", use_container_width=True):
                st.success(f"📞 Calling {nearest['phone']}...")
        
        with col2:
            if st.button("🚑 Call Ambulance", key="emergency_ambulance", use_container_width=True):
                st.success("🚑 Ambulance dispatched to your location")
        
        with col3:
            if st.button("📍 Share Location", key="emergency_share", use_container_width=True):
                st.success("📍 Location shared with emergency services")
        
        # Emergency instructions
        st.subheader("📋 Emergency Instructions")
        
        emergency_steps = [
            "📞 Call the hospital emergency number immediately",
            "🚑 If severe, call ambulance services (108/911)",
            "📍 Stay on the line and provide your exact location",
            "🤰 Follow operator instructions carefully",
            "💧 Keep hydrated if possible",
            "🧘 Stay calm and breathe slowly",
            "👥 Have someone stay with you if possible"
        ]
        
        for step in emergency_steps:
            st.info(step)
        
        # Available emergency doctors
        st.subheader("👥 Available Emergency Doctors")
        
        emergency_doctors = []
        for hospital in emergency_hospitals[:3]:  # Top 3 nearest
            for doctor in hospital['doctors']:
                if doctor['available'] and ('Emergency' in doctor['specialization'] or 'Obstetrics' in doctor['specialization']):
                    emergency_doctors.append((hospital, doctor))
        
        if emergency_doctors:
            for hospital, doctor in emergency_doctors:
                st.markdown(f"""
                <div class="doctor-card">
                    <h4>👨‍⚕️ Dr. {doctor['name']}</h4>
                    <p>🏥 **Hospital:** {hospital['name']} ({hospital['distance']:.1f} km)</p>
                    <p>🏥 **Specialization:** {doctor['specialization']}</p>
                    <p>📞 **Emergency Contact:** {doctor['phone']}</p>
                    <p>⭐ **Rating:** {doctor['rating']}/5.0</p>
                </div>
                """, unsafe_allow_html=True)
                
                if st.button(f"📞 Contact Dr. {doctor['name']}", key=f"emergency_doc_{doctor['name']}"):
                    st.success(f"📞 Emergency contact made with Dr. {doctor['name']}")
        else:
            st.warning("No emergency doctors currently available. Please call the hospital directly.")
    else:
        st.error("No emergency hospitals found in your area. Please call national emergency services: 108")

# Main application logic
def main():
    # Apply theme CSS
    st.markdown(get_theme_css(), unsafe_allow_html=True)
    
    # Navigation
    navigation()
    
    # Page routing
    if st.session_state.page == 'gps_home':
        gps_home_page()
    elif st.session_state.page == 'hospital_map':
        hospital_map_page()
    elif st.session_state.page == 'hospital_list':
        hospital_list_page()
    elif st.session_state.page == 'hospital_details':
        hospital_details_page()
    elif st.session_state.page == 'emergency':
        emergency_page()
    
    # Footer
    footer_color = "#666" if st.session_state.theme == 'light' else "#999"
    st.markdown("---")
    st.markdown(f"""
    <div style='text-align: center; color: {footer_color}; padding: 20px;'>
        <p>🤰 Maternal-Guard & Life-Link GPS Edition | AI-Driven Maternal Care with Real-time Location Services</p>
        <p>📧 Contact: info@maternalguard.org | 📞 Emergency Hotline: 1800-MOM-HELP</p>
        <p><em>Bridging the gap between academic institutes and hospitals with GPS technology</em></p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()