import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler, OrdinalEncoder
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

# Load and preprocess data
df = pd.read_csv('content\Activity class (1) (1).csv')
df = df.drop(columns=['Unnamed: 0.1', 'Unnamed: 0', 'Country'])

# Encode categorical variables
for col in ['Safty_level', 'Activity_Class', 'Continent']:
    ordinal_encoder = OrdinalEncoder(categories=[df[col].unique()])
    df[col] = ordinal_encoder.fit_transform(df[[col]])

# Load additional data
df_ = pd.read_csv('content\Activity class (1) (1).csv')
df_activity_classes = pd.read_csv("content\Activity_class.csv")
df_languages = pd.read_csv('content\df_lang_des.csv')

# Define selections
selected_activities = [1, 5, 3]  # Food & Drink, Adventure & Thrill, Water-Based
selected_continents = [1, 4]     # Using numerical continent codes

# Filter data
filtered = df[
    df['Activity_Class'].isin(selected_activities) &
    df['Continent'].isin(selected_continents) &
    (df['Safty_level'] >= 0) & (df['Safty_level'] <= 4)
].copy()

if len(filtered) >= 5:
    # Cluster analysis
    X = filtered[['Latitude', 'Longitude']]
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # =============================================
    # 1. Elbow Method Visualization
    # =============================================
    wcss = []
    silhouette_scores = []
    max_clusters = min(10, len(filtered)-1)
    k_values = range(2, max_clusters+1)
    
    for k in k_values:
        kmeans = KMeans(n_clusters=k, random_state=42)
        kmeans.fit(X_scaled)
        wcss.append(kmeans.inertia_)
        score = silhouette_score(X_scaled, kmeans.labels_)
        silhouette_scores.append(score)
    
    plt.figure(figsize=(12, 5))
    plt.subplot(1, 2, 1)
    plt.plot(k_values, wcss, 'bo-')
    plt.xlabel('Number of clusters')
    plt.ylabel('WCSS')
    plt.title('Elbow Method')
    
    plt.subplot(1, 2, 2)
    plt.plot(k_values, silhouette_scores, 'go-')
    plt.xlabel('Number of clusters')
    plt.ylabel('Silhouette Score')
    plt.title('Silhouette Analysis')
    plt.tight_layout()
    plt.show()
    
    # Determine optimal clusters
    optimal_k = k_values[np.argmax(silhouette_scores)]
    print(f"\nOptimal number of clusters: {optimal_k} (based on silhouette score)")
    
    # =============================================
    # 2. Final Clustering Visualization
    # =============================================
    final_kmeans = KMeans(n_clusters=optimal_k, random_state=42)
    final_kmeans.fit(X_scaled)
    filtered['Cluster'] = final_kmeans.labels_
    
    # Get cluster centers
    recommended_locations = scaler.inverse_transform(final_kmeans.cluster_centers_)
    recommendations = pd.DataFrame(recommended_locations,
                                 columns=['Latitude', 'Longitude'])
    
    # Plot clusters
    plt.figure(figsize=(10, 8))
    colors = plt.cm.tab20(np.linspace(0, 1, optimal_k))
    
    for cluster_id in range(optimal_k):
        cluster_data = filtered[filtered['Cluster'] == cluster_id]
        plt.scatter(cluster_data['Longitude'], cluster_data['Latitude'],
                   color=colors[cluster_id], label=f'Cluster {cluster_id}', alpha=0.7)
        
        centroid = recommendations.iloc[cluster_id]
        plt.scatter(centroid['Longitude'], centroid['Latitude'],
                   color=colors[cluster_id], marker='X', s=200,
                   edgecolor='black', linewidth=2)
    
    plt.xlabel('Longitude')
    plt.ylabel('Latitude')
    plt.title(f'Geographic Clusters (k={optimal_k})')
    plt.legend()
    plt.grid()
    plt.show()
    
    # =============================================
    # 3. Get matching locations with full details
    # =============================================
    matching_locations = pd.DataFrame()
    for _, row in filtered.iterrows():
        matches = df_[
            (df_['Latitude'] == row['Latitude']) &
            (df_['Longitude'] == row['Longitude']) &
            (df['Activity_Class'].isin(selected_activities))
        ]
        matching_locations = pd.concat([matching_locations, matches])
    matching_locations = matching_locations.drop_duplicates()
    
    # Merge with activity and language data
    merged_df = pd.merge(matching_locations, df_activity_classes, 
                        on=['Country', 'Activity_Class'], how='left')
    final_output = pd.merge(merged_df, 
                           df_languages[['Country', 'Language_1']].drop_duplicates(),
                           on='Country', how='left').fillna({'Language_1': 'Language data not available'})
    
    # Prepare safety level ordering
    safety_order = ['Low', 'Medium', 'High', 'Very High']
    final_output['Safty_level'] = pd.Categorical(final_output['Safty_level'], 
                                               categories=safety_order, ordered=True)
    
    # Sort and organize final output
    final_output_sorted = final_output.sort_values(['Continent', 'Safty_level'])
    
    # =============================================
    # 4. FINAL OUTPUT - Everything organized together
    # =============================================
    print("\n" + "="*100)
    print("ACTIVITIES GROUPED BY CONTINENT & SAFETY LEVEL".center(100))
    print("="*100)
    
    for continent, continent_group in final_output_sorted.groupby('Continent'):
        print(f"\n🌍 CONTINENT: {continent.upper()}")
        print("="*100)
        
        for safety, safety_group in continent_group.groupby('Safty_level'):
            print(f"\n🛡️ SAFETY LEVEL: {safety}")
            print("-"*100)
            
            for location_key, location_group in safety_group.groupby(
                ['Country', 'Latitude', 'Longitude', 'Language_1', 'Activity_Class']):
                
                country, lat, lon, language, activity_class = location_key
                
                print(f"\n📍 {country.upper()}")
                print(f"  📍 Coordinates: {lat:.4f}°N, {lon:.4f}°E")
                print(f"  🗣️ Language: {language.split(',')[0]}")
                print(f"  🎯 Activity Type: {activity_class}")
                
                activities = location_group['Activity Title'].dropna().unique()
                if len(activities) > 0:
                    for i, activity in enumerate(activities, 1):
                        print(f"    {i}. {activity}")
                else:
                    print("    No activities found for this category")
                
                print("-"*50)
        
        print("\n" + "="*100)
else:
    print("Not enough data points found for clustering with current selections")