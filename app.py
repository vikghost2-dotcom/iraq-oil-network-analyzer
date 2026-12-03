import folium
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

from data.seed_data import build_sample_network

st.set_page_config(
    page_title="Oil Infrastructure & Supply Chain Network Analyzer",
    layout="wide",
)

st.title("Oil Infrastructure & Supply Chain Network Analyzer")
st.caption("تحليل منشآت النفط ومسارات الإمداد الرسمية وغير الرسمية")

net = build_sample_network()

# الفلاتر من الشريط الجانبي
st.sidebar.header("فلاتر الشبكة")
selected_types = st.sidebar.multiselect(
    "نوع المنشأة",
    options=["Field", "Refinery", "Crossing"],
    default=["Field", "Refinery", "Crossing"],
)
selected_statuses = st.sidebar.multiselect(
    "حالة المنشأة",
    options=["Active", "Maintenance", "Alert"],
    default=["Active", "Maintenance", "Alert"],
)
selected_routes = st.sidebar.multiselect(
    "نوع المسار",
    options=["Official", "Unofficial"],
    default=["Official", "Unofficial"],
)
selected_risks = st.sidebar.multiselect(
    "مستوى المخاطر",
    options=["Low", "Medium", "High"],
    default=["Low", "Medium", "High"],
)

filtered_assets = net.filter_assets(asset_types=selected_types, statuses=selected_statuses)
filtered_routes = net.filter_routes(route_types=selected_routes, risk_levels=selected_risks)

# المؤشرات العلوية
col1, col2, col3, col4 = st.columns(4)
col1.metric("عدد المنشآت", len(filtered_assets))
col2.metric("عدد المسارات", len(filtered_routes))
col3.metric(
    "إجمالي التدفق على المسارات (BPD)",
    f"{sum(r.volume_bpd for r in filtered_routes):,}",
)
col4.metric(
    "مسارات غير رسمية",
    sum(1 for r in filtered_routes if r.route_type == "Unofficial"),
)

# الخريطة
m= folium.Map(
    location=[33.2232, 43.6793],  # مركز العراق الجغرافي
    zoom_start=6,
    min_zoom=5,
    max_bounds=True,
    tiles="OpenStreetMap",
)

# ضبط حدود العرض لتشمل كامل العراق بدقة
m.fit_bounds([[29.06, 38.79], [37.38, 48.57]])

icon_colors = {
    "Field": "green",
    "Refinery": "blue",
    "Crossing": "orange",
}

for asset in filtered_assets:
    color = "red" if asset.status == "Alert" else icon_colors.get(asset.asset_type, "gray")
    popup_html = (
        f"<b>{asset.name}</b> ({asset.id})<br>"
        f"النوع: {asset.asset_type}<br>"
        f"المحافظة: {asset.region}<br>"
        f"الطاقة: {asset.capacity_bpd:,} BPD<br>"
        f"الحالة: {asset.status}"
    )
    folium.Marker(
        location=[asset.lat, asset.lon],
        popup=folium.Popup(popup_html, max_width=250),
        tooltip=f"{asset.name} [{asset.asset_type}]",
        icon=folium.Icon(color=color, icon="industry", prefix="fa"),
    ).add_to(m)

for route in filtered_routes:
    origin = net.get_asset_by_id(route.origin_id)
    dest = net.get_asset_by_id(route.destination_id)
    if not origin or not dest:
        continue

    coords = route.waypoints if route.waypoints else [(origin.lat, origin.lon), (dest.lat, dest.lon)]
    is_unofficial = route.route_type == "Unofficial"
    line_color = "#d62728" if is_unofficial else "#1f77b4"
    dash_pattern = "8, 6" if is_unofficial else None

    popup_route = (
        f"<b>{route.name}</b> ({route.id})<br>"
        f"النوع: {route.route_type} ({route.transport_mode})<br>"
        f"الكمية: {route.volume_bpd:,} BPD<br>"
        f"المخاطر: {route.risk_level}"
    )
    folium.PolyLine(
        locations=coords,
        color=line_color,
        weight=4 if not is_unofficial else 3,
        opacity=0.85,
        dash_array=dash_pattern,
        popup=folium.Popup(popup_route, max_width=250),
        tooltip=f"{route.name} ({route.route_type})",
    ).add_to(m)

st_folium(m, width=None, height=520)

# الجداول التفصيلية
st.subheader("جدول المنشآت")
if filtered_assets:
    st.dataframe(
        pd.DataFrame([a.__dict__ for a in filtered_assets]),
        use_container_width=True,
    )
else:
    st.info("لا توجد منشآت مطابقة للفلاتر الحالية.")

st.subheader("جدول مسارات الإمداد")
if filtered_routes:
    st.dataframe(
        pd.DataFrame([{k: v for k, v in r.__dict__.items() if k != "waypoints"} for r in filtered_routes]),
        use_container_width=True,
    )
else:
    st.info("لا توجد مسارات مطابقة للفلاتر الحالية.")
st.divider()
st.subheader("فريق التطوير")

col_a, col_b, col_c = st.columns(3)

with col_a:
    st.write("حسين الأسدي")
    st.link_button("Telegram: @A_SDE", "https://t.me/A_SDE")

with col_b:
    st.write("علي حسن")
    st.link_button("Telegram: @E12_en", "https://t.me/E12_en")

with col_c:
    st.write("سيد فؤاد")
    st.link_button("Telegram: @F2004_w", "https://t.me/F2004_w")