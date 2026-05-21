import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score, davies_bouldin_score, calinski_harabasz_score

# Label kategori untuk k=5 klaster
# Diurutkan berdasarkan rata-rata PoU + Stunting (proxy kerentanan)
CLUSTER_LABELS = {
    0: 'Klaster A',
    1: 'Klaster B',
    2: 'Klaster C',
    3: 'Klaster D',
    4: 'Klaster E',
}

CLUSTER_COLORS = {
    0: '#22c55e',   # hijau
    1: '#84cc16',   # hijau muda
    2: '#eab308',   # kuning
    3: '#f97316',   # oranye
    4: '#ef4444',   # merah
}

def prepare_data(records):
    """Konversi list dict wilayah ke DataFrame siap pakai."""
    df = pd.DataFrame(records)
    features = ['pou', 'produksi_padi', 'stunting', 'pengeluaran_makanan']
    data = df[features].astype(float)
    return df, data, features

def normalize(data):
    scaler = MinMaxScaler()
    scaled = scaler.fit_transform(data)
    return scaled, scaler

def run_elbow(data_scaled, k_range=range(2, 10)):
    """Hitung inertia untuk elbow method."""
    inertias = []
    for k in k_range:
        km = KMeans(n_clusters=k, init='k-means++', random_state=42, n_init=20)
        km.fit(data_scaled)
        inertias.append({'k': k, 'inertia': round(km.inertia_, 4)})
    return inertias

def run_silhouette_scan(data_scaled, k_range=range(2, 8)):
    """Hitung Silhouette, DBI, CHI untuk tiap k."""
    results = []
    for k in k_range:
        km = KMeans(n_clusters=k, init='k-means++', random_state=42, n_init=20)
        labels = km.fit_predict(data_scaled)
        sil = round(silhouette_score(data_scaled, labels), 6)
        dbi = round(davies_bouldin_score(data_scaled, labels), 6)
        chi = round(calinski_harabasz_score(data_scaled, labels), 6)
        results.append({'k': k, 'silhouette': sil, 'dbi': dbi, 'chi': chi, 'inertia': round(km.inertia_, 4)})
    return results

def compute_pbw(eval_results):
    """Hitung PBW score dari hasil evaluasi."""
    df = pd.DataFrame(eval_results)
    df['dbi_inv'] = 1 / df['dbi']

    def minmax(col):
        mn, mx = col.min(), col.max()
        if mx == mn:
            return col * 0
        return (col - mn) / (mx - mn)

    df['sil_norm'] = minmax(df['silhouette'])
    df['dbi_norm'] = minmax(df['dbi_inv'])
    df['chi_norm'] = minmax(df['chi'])
    df['pbw_score'] = (df['sil_norm'] + df['dbi_norm'] + df['chi_norm']) / 3
    df['pbw_score'] = df['pbw_score'].round(6)
    return df[['k', 'silhouette', 'dbi', 'chi', 'inertia', 'pbw_score']].to_dict(orient='records')

def run_kmeans(records, k=5):
    """Jalankan K-Means penuh dan return hasil lengkap."""
    df, data, features = prepare_data(records)
    data_scaled, scaler = normalize(data)

    # Clustering
    km = KMeans(n_clusters=k, init='k-means++', random_state=42, n_init=20)
    labels = km.fit_predict(data_scaled)

    # Metrics
    sil = round(silhouette_score(data_scaled, labels), 6)
    dbi = round(davies_bouldin_score(data_scaled, labels), 6)
    chi = round(calinski_harabasz_score(data_scaled, labels), 6)
    inertia = round(km.inertia_, 4)

    # PCA untuk scatter plot
    pca = PCA(n_components=2, random_state=42)
    pca_coords = pca.fit_transform(data_scaled)

    # Urutkan cluster berdasarkan rata-rata PoU + Stunting (ascending = paling aman)
    df['cluster_raw'] = labels
    df['pca_x'] = pca_coords[:, 0]
    df['pca_y'] = pca_coords[:, 1]

    cluster_means = df.groupby('cluster_raw')[['pou', 'stunting']].mean().sum(axis=1).sort_values()
    rank_map = {old: new for new, old in enumerate(cluster_means.index)}
    df['cluster_label'] = df['cluster_raw'].map(rank_map)

    # Centroid (dalam skala asli)
    centroids_scaled = km.cluster_centers_
    centroids_original = scaler.inverse_transform(centroids_scaled)
    centroid_list = []
    for i, c in enumerate(centroids_original):
        # Map ke label baru
        new_label = rank_map[i]
        centroid_list.append({
            'cluster_raw': i,
            'cluster_label': new_label,
            'kategori': CLUSTER_LABELS[new_label],
            'pou': round(c[0], 4),
            'produksi_padi': round(c[1], 4),
            'stunting': round(c[2], 4),
            'pengeluaran_makanan': round(c[3], 4),
        })
    centroid_list.sort(key=lambda x: x['cluster_label'])

    # Rata-rata indikator per cluster
    cluster_summary = []
    for cl in range(k):
        subset = df[df['cluster_label'] == cl]
        cluster_summary.append({
            'cluster_label': cl,
            'kategori': CLUSTER_LABELS[cl],
            'count': len(subset),
            'avg_pou': round(subset['pou'].mean(), 4),
            'avg_produksi': round(subset['produksi_padi'].mean(), 4),
            'avg_stunting': round(subset['stunting'].mean(), 4),
            'avg_pengeluaran': round(subset['pengeluaran_makanan'].mean(), 4),
        })

    # Hasil per wilayah
    results = []
    for _, row in df.iterrows():
        cl = int(row['cluster_label'])
        results.append({
            'wilayah_id': int(row['id']) if 'id' in row else None,
            'nama_kabupaten': row['nama_kabupaten'],
            'cluster_label': cl,
            'kategori': CLUSTER_LABELS[cl],
            'pca_x': round(float(row['pca_x']), 6),
            'pca_y': round(float(row['pca_y']), 6),
            'pou': row['pou'],
            'produksi_padi': row['produksi_padi'],
            'stunting': row['stunting'],
            'pengeluaran_makanan': row['pengeluaran_makanan'],
        })

    return {
        'k': k,
        'silhouette_score': sil,
        'dbi': dbi,
        'chi': chi,
        'inertia': inertia,
        'results': results,
        'centroids': centroid_list,
        'cluster_summary': cluster_summary,
    }

def get_elbow_and_eval(records):
    """Return elbow + evaluasi lengkap untuk halaman clustering."""
    _, data, _ = prepare_data(records)
    data_scaled, _ = normalize(data)
    elbow = run_elbow(data_scaled, range(2, 10))
    eval_results = run_silhouette_scan(data_scaled, range(2, 8))
    pbw = compute_pbw(eval_results)
    return elbow, pbw
