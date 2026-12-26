import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import r2_score, mean_squared_error, accuracy_score, confusion_matrix
import traceback

st.set_page_config(page_title="DataViz Studio", layout="wide")
st.title("📊 CSV & Excel Graph Visualizer")

if 'dark_mode_setting' not in st.session_state: st.session_state.dark_mode_setting = True

def applyCustomTheme(is_dark):
    if is_dark:
        plt.style.use('dark_background')
        st.markdown("""
            <style>
            .stApp {
                background-color: #0E1117;
                color: #FAFAFA;
            }
            .stButton>button {
                background-color: #4F8BF9;
                color: white;
            }
            </style>
        """, unsafe_allow_html=True)
    else:
        plt.style.use('default')
        st.markdown("""
            <style>
            .stApp {
                background-color: #FFFFFF;
                color: #31333F;
            }
            .stButton>button {
                background-color: #4F8BF9;
                color: white;
            }
            </style>
        """, unsafe_allow_html=True)

def get_recommended_chart_type(df, x_col, y_col=None):
    if x_col is None:
        return None
    
    x_is_numeric = pd.api.types.is_numeric_dtype(df[x_col])
    x_is_datetime = pd.api.types.is_datetime64_any_dtype(df[x_col])
    x_unique_count = df[x_col].nunique()
    
    y_is_numeric = pd.api.types.is_numeric_dtype(df[y_col]) if y_col else False
    
    if y_col:
        # Two columns selected
        if x_is_datetime and y_is_numeric:
            return "line"
        elif x_is_numeric and y_is_numeric:
            if x_unique_count > 20: # Many unique X values -> Scatter usually better
                return "scatter"
            else:
                return "bar"
        elif not x_is_numeric and y_is_numeric:
            return "bar"
        elif x_is_numeric and not y_is_numeric:
            return "box" # Numeric X, Categorical Y
    else:
        # Only X selected
        if x_is_numeric:
            return "histogram"
        else:
            return "pie"
            
    return None

with st.sidebar:
    st.header("Settings")
    toggle_val = st.toggle("Dark Mode", value=st.session_state.dark_mode_setting, key="theme_switch")

    if toggle_val != st.session_state.dark_mode_setting:
        st.session_state.dark_mode_setting = toggle_val
        st.rerun()

applyCustomTheme(st.session_state.dark_mode_setting)
st.sidebar.write(f"**Current theme:** {'🌙 Dark' if st.session_state.dark_mode_setting else '☀️ Light'}")

st.header("Data Upload")
uploadedFile = st.file_uploader("Upload a CSV or Excel file", type=["csv", "xlsx", "xls"])

if "my_data" not in st.session_state: st.session_state.my_data = None
if "file_name_var" not in st.session_state: st.session_state.file_name_var = None

if uploadedFile:
    try:
        if uploadedFile.name.endswith('.csv'):
            st.session_state.my_data = pd.read_csv(uploadedFile)
        else:
            st.session_state.my_data = pd.read_excel(uploadedFile)
            
        st.session_state.file_name_var = uploadedFile.name
        st.success(f"✅ Successfully loaded: {uploadedFile.name}")
        st.write(f"**Dataset shape:** {st.session_state.my_data.shape}")
        
        with st.expander("📋 Data Preview"):
            st.dataframe(st.session_state.my_data.head())
            
        with st.expander("🧹 Data Cleaning"):
            if st.button("Remove Duplicate Rows"):
                initial_rows = len(st.session_state.my_data)
                st.session_state.my_data = st.session_state.my_data.drop_duplicates()
                removed_rows = initial_rows - len(st.session_state.my_data)
                if removed_rows > 0:
                    st.success(f"Removed {removed_rows} duplicate rows!")
                else:
                    st.info("No duplicate rows found.")
            
    except Exception as err:
        st.error(f"❌ Failed to read file: {err}")

st.header("Graph Configuration")

if st.session_state.my_data is not None:
    # Create Tabs
    tab_viz, tab_stats, tab_eda, tab_ml = st.tabs(["📈 Visualization", "🔢 Statistics", "🤖 Auto EDA", "🧠 Model Builder"])
    
    # --- VISUALIZATION TAB ---
    with tab_viz:
        st.subheader("Chart Settings")
        column_list = list(st.session_state.my_data.columns)
        colA, colB = st.columns(2)
        with colA:
            selected_graph = st.selectbox("Select graph type", ["bar", "line", "scatter", "pie", "histogram", "heatmap", "box"], help="Choose the type of visualization")
        with colB:
            color_input = st.color_picker("Pick a specific color", "#4F8BF9") if selected_graph in ["bar", "line", "scatter", "histogram"] else None

        st.subheader("Data Mapping")
        x_col = None
        y_col = None
        color_col = None
        
        if selected_graph in ["bar", "line", "scatter", "box"]:
            c1, c2, c3 = st.columns(3)
            with c1:
                x_col = st.selectbox("X-axis column", column_list, key="x_select")
            with c2:
                y_col = st.selectbox("Y-axis column", column_list, key="y_select")
            with c3:
                color_col = st.selectbox("Color/Group by (Optional)", [None] + column_list, key="color_select")
                
            # Smart Recommendation
            if x_col and y_col:
                rec_chart = get_recommended_chart_type(st.session_state.my_data, x_col, y_col)
                if rec_chart:
                    st.info(f"💡 Smart Recommendation: **{rec_chart.capitalize()} Chart** seems appropriate for this data.")

        elif selected_graph == "histogram":
            x_col = st.selectbox("Column for distribution", column_list)
            color_col = st.selectbox("Color/Group by (Optional)", [None] + column_list, key="hist_color")
            
            if x_col:
                rec_chart = get_recommended_chart_type(st.session_state.my_data, x_col)
                if rec_chart == "histogram":
                     st.caption("✅ Good choice for numeric distribution.")

        elif selected_graph == "pie":
            x_col = st.selectbox("Category Column", column_list)
            y_col = st.selectbox("Values Column (Optional - counts if empty)", [None] + column_list)
            
            if x_col:
                 rec_chart = get_recommended_chart_type(st.session_state.my_data, x_col)
                 if rec_chart == "pie":
                     st.caption("✅ Good choice for categorical proportions.")

        elif selected_graph == "heatmap":
            st.info("🔍 Heatmap will automatically use all numeric columns for correlation analysis")

        if st.button("🚀 Generate Graph", type="primary"):
            try:
                df = st.session_state.my_data
                fig = None
                code_output = ""
                fname = st.session_state.file_name_var
                load_cmd = f"pd.read_csv('{fname}')" if fname.endswith('.csv') else f"pd.read_excel('{fname}')"
                
                # Plotly Implementation
                if selected_graph == "bar":
                    fig = px.bar(df, x=x_col, y=y_col, color=color_col if color_col else None, 
                                 title=f"{y_col} vs {x_col}", template="plotly_dark" if st.session_state.dark_mode_setting else "plotly_white")
                    if not color_col: fig.update_traces(marker_color=color_input)
                    
                    code_output = f"""import pandas as pd
import plotly.express as px

# Load data
df = {load_cmd}

# Create plot
fig = px.bar(df, x='{x_col}', y='{y_col}', color='{color_col}' if '{color_col}' != 'None' else None, title='{y_col} vs {x_col}')
fig.show()"""

                elif selected_graph == "line":
                    fig = px.line(df, x=x_col, y=y_col, color=color_col if color_col else None,
                                  title=f"{y_col} vs {x_col}", markers=True, template="plotly_dark" if st.session_state.dark_mode_setting else "plotly_white")
                    if not color_col: fig.update_traces(line_color=color_input)
                    
                    code_output = f"""import pandas as pd
import plotly.express as px

# Load data
df = {load_cmd}

# Create plot
fig = px.line(df, x='{x_col}', y='{y_col}', color='{color_col}' if '{color_col}' != 'None' else None, title='{y_col} vs {x_col}', markers=True)
fig.show()"""

                elif selected_graph == "scatter":
                    fig = px.scatter(df, x=x_col, y=y_col, color=color_col if color_col else None,
                                     title=f"{y_col} vs {x_col}", template="plotly_dark" if st.session_state.dark_mode_setting else "plotly_white")
                    if not color_col: fig.update_traces(marker_color=color_input)

                    code_output = f"""import pandas as pd
import plotly.express as px

# Load data
df = {load_cmd}

# Create plot
fig = px.scatter(df, x='{x_col}', y='{y_col}', color='{color_col}' if '{color_col}' != 'None' else None, title='{y_col} vs {x_col}')
fig.show()"""

                elif selected_graph == "pie":
                    if y_col:
                        fig = px.pie(df, names=x_col, values=y_col, title=f"Distribution of {x_col}")
                    else:
                        fig = px.pie(df, names=x_col, title=f"Distribution of {x_col}")
                    
                    code_output = f"""import pandas as pd
import plotly.express as px

# Load data
df = {load_cmd}

# Create plot
fig = px.pie(df, names='{x_col}', values='{y_col}' if '{y_col}' != 'None' else None, title='Distribution of {x_col}')
fig.show()"""

                elif selected_graph == "histogram":
                    fig = px.histogram(df, x=x_col, color=color_col if color_col else None,
                                       title=f"Distribution of {x_col}", template="plotly_dark" if st.session_state.dark_mode_setting else "plotly_white")
                    if not color_col: fig.update_traces(marker_color=color_input)

                    code_output = f"""import pandas as pd
import plotly.express as px

# Load data
df = {load_cmd}

# Create plot
fig = px.histogram(df, x='{x_col}', color='{color_col}' if '{color_col}' != 'None' else None, title='Distribution of {x_col}')
fig.show()"""

                elif selected_graph == "box":
                    fig = px.box(df, x=x_col, y=y_col, color=color_col if color_col else None,
                                 title=f"Box Plot of {y_col} by {x_col}", template="plotly_dark" if st.session_state.dark_mode_setting else "plotly_white")
                    
                    code_output = f"""import pandas as pd
import plotly.express as px

# Load data
df = {load_cmd}

# Create plot
fig = px.box(df, x='{x_col}', y='{y_col}', color='{color_col}' if '{color_col}' != 'None' else None, title='Box Plot of {y_col} by {x_col}')
fig.show()"""

                elif selected_graph == "heatmap":
                    numeric_cols = df.select_dtypes(include="number")
                    if numeric_cols.shape[1] < 2:
                        st.error("Need at least two numeric columns for heatmap.")
                    else:
                        corr = numeric_cols.corr()
                        fig = px.imshow(corr, text_auto=True, aspect="auto", color_continuous_scale="RdBu_r", title="Correlation Matrix")
                        
                        code_output = f"""import pandas as pd
import plotly.express as px

# Load data
df = {load_cmd}

# Create plot
corr = df.select_dtypes(include='number').corr()
fig = px.imshow(corr, text_auto=True, aspect="auto", color_continuous_scale="RdBu_r", title="Correlation Matrix")
fig.show()"""

                if fig:
                    st.plotly_chart(fig, use_container_width=True)
                    
                    with st.expander("🐍 View Generated Python Code"):
                        st.code(code_output, language="python")

            except Exception as e:
                st.error(f"❌ Error generating plot: {e}")

    # --- STATISTICS TAB ---
    with tab_stats:
        st.header("🔢 Data Statistics")
        df = st.session_state.my_data
        
        st.subheader("Descriptive Statistics")
        st.dataframe(df.describe(), use_container_width=True)
        
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Missing Values")
            missing_data = df.isnull().sum()
            st.dataframe(missing_data[missing_data > 0], use_container_width=True)
            if missing_data.sum() == 0:
                st.success("✨ No missing values found!")
        
        with col2:
            st.subheader("Data Types")
            st.dataframe(df.dtypes.astype(str), use_container_width=True)
            
        st.download_button(
            label="📥 Download Processed Data as CSV",
            data=df.to_csv(index=False).encode('utf-8'),
            file_name=f"processed_{st.session_state.file_name_var.split('.')[0]}.csv",
            mime='text/csv',
        )

    # --- AUTO EDA TAB ---
    with tab_eda:
        st.header("🤖 Automated Exploratory Data Analysis")
        df = st.session_state.my_data
        
        st.subheader("1. Dataset Overview")
        c1, c2, c3 = st.columns(3)
        c1.metric("Rows", df.shape[0])
        c2.metric("Columns", df.shape[1])
        c3.metric("Duplicates", df.duplicated().sum())
        
        st.subheader("2. Correlation Analysis")
        numeric_df = df.select_dtypes(include=['number'])
        if not numeric_df.empty:
            corr = numeric_df.corr()
            fig_corr = px.imshow(corr, text_auto=True, color_continuous_scale="RdBu_r", title="Correlation Heatmap")
            st.plotly_chart(fig_corr, use_container_width=True)
        else:
            st.info("No numeric columns found for correlation analysis.")
            
        st.subheader("3. Distribution Analysis")
        # Limit to first 10 columns to avoid overwhelming UI
        cols_to_plot = df.columns[:10]
        for col in cols_to_plot:
            with st.expander(f"Distribution of {col}"):
                if pd.api.types.is_numeric_dtype(df[col]):
                    fig_dist = px.histogram(df, x=col, title=f"Histogram of {col}", template="plotly_dark" if st.session_state.dark_mode_setting else "plotly_white")
                    st.plotly_chart(fig_dist, use_container_width=True)
                else:
                    fig_dist = px.bar(df[col].value_counts().reset_index(), x='index', y=col, title=f"Count of {col}", template="plotly_dark" if st.session_state.dark_mode_setting else "plotly_white")
                    st.plotly_chart(fig_dist, use_container_width=True)
        if len(df.columns) > 10:
            st.info(f"Showing first 10 columns. Total columns: {len(df.columns)}")

    # --- ML BUILDER TAB ---
    with tab_ml:
        st.header("🧠 Machine Learning Model Builder")
        df = st.session_state.my_data
        
        c1, c2 = st.columns([1, 2])
        with c1:
            st.subheader("Configuration")
            target_col = st.selectbox("Select Target Variable (Label)", df.columns)
            feature_cols = st.multiselect("Select Feature Variables (Input)", [c for c in df.columns if c != target_col], default=[c for c in df.columns if c != target_col])
            
            split_ratio = st.slider("Train/Test Split Ratio", 0.1, 0.9, 0.8)
            
            # Determine problem type
            is_classification = False
            if pd.api.types.is_numeric_dtype(df[target_col]) and df[target_col].nunique() > 10:
                problem_type = "Regression"
            else:
                problem_type = "Classification"
                is_classification = True
            
            st.info(f"Detected Problem Type: **{problem_type}**")
            
            model_type = st.selectbox("Select Model", 
                                      ["Linear Regression", "Random Forest Regressor"] if not is_classification else ["Logistic Regression", "Random Forest Classifier"])
            
            train_btn = st.button("🚀 Train Model")
            
        with c2:
            st.subheader("Model Results")
            if train_btn:
                if not feature_cols:
                    st.error("Please select at least one feature.")
                else:
                    try:
                        # Prepare data
                        X = df[feature_cols]
                        y = df[target_col]
                        
                        # Handle missing values simply (drop for now)
                        if X.isnull().any().any() or y.isnull().any():
                            st.warning("Missing values detected. Dropping rows with missing values for training.")
                            combined = pd.concat([X, y], axis=1).dropna()
                            X = combined[feature_cols]
                            y = combined[target_col]
                        
                        if len(X) == 0:
                            st.error("❌ No data left after dropping missing values. Please check your dataset.")
                        else:
                            # Encode categorical features if any
                            X = pd.get_dummies(X, drop_first=True)
                            
                            # Encode target if classification
                            if is_classification:
                                le = LabelEncoder()
                                y = le.fit_transform(y)
                            
                            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=(1-split_ratio), random_state=42)
                            
                            model = None
                            if model_type == "Linear Regression":
                                model = LinearRegression()
                            elif model_type == "Random Forest Regressor":
                                model = RandomForestRegressor()
                            elif model_type == "Logistic Regression":
                                model = LogisticRegression()
                            elif model_type == "Random Forest Classifier":
                                model = RandomForestClassifier()
                                
                            model.fit(X_train, y_train)
                            y_pred = model.predict(X_test)
                            
                            if is_classification:
                                acc = accuracy_score(y_test, y_pred)
                                st.success(f"**Accuracy:** {acc:.4f}")
                                
                                cm = confusion_matrix(y_test, y_pred)
                                fig_cm = px.imshow(cm, text_auto=True, title="Confusion Matrix", color_continuous_scale="Blues")
                                st.plotly_chart(fig_cm, use_container_width=True)
                            else:
                                r2 = r2_score(y_test, y_pred)
                                mse = mean_squared_error(y_test, y_pred)
                                st.success(f"**R² Score:** {r2:.4f}")
                                st.write(f"**Mean Squared Error:** {mse:.4f}")
                                
                                fig_res = px.scatter(x=y_test, y=y_pred, labels={'x': 'Actual', 'y': 'Predicted'}, title="Actual vs Predicted")
                                fig_res.add_shape(type="line", line=dict(dash='dash'), x0=y.min(), y0=y.min(), x1=y.max(), y1=y.max())
                                st.plotly_chart(fig_res, use_container_width=True)
                            
                    except Exception as e:
                        st.error(f"❌ Training failed: {e}")
                        st.code(traceback.format_exc())

else:
    st.info("📁 Please upload a CSV or Excel file to begin visualization.")

st.markdown("---")
st.markdown("### 💡 Tips")
st.markdown("""
- For best results, ensure your data has headers
- Use color names ('red', 'blue') or hex codes ('#ff0000')
- Heatmaps work best with numeric data
- Large datasets may take longer to process
""")