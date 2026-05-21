import os
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from dotenv import load_dotenv
from database import db, init_db
from models import Wilayah, ClusterResult, ClusterConfig
from kmeans_engine import run_kmeans, get_elbow_and_eval, CLUSTER_LABELS, CLUSTER_COLORS

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'dev-secret-key')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///food_security.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

init_db(app)

# ─────────────────────────────────────────────
# CONTEXT PROCESSOR
# ─────────────────────────────────────────────
@app.context_processor
def inject_globals():
    latest = ClusterConfig.query.filter_by(is_selected=True).order_by(ClusterConfig.created_at.desc()).first()
    return dict(
        cluster_labels=CLUSTER_LABELS,
        cluster_colors=CLUSTER_COLORS,
        latest_config=latest,
    )

# ─────────────────────────────────────────────
# DASHBOARD
# ─────────────────────────────────────────────
@app.route('/')
@app.route('/dashboard')
def dashboard():
    total_wilayah = Wilayah.query.count()
    total_clustered = ClusterResult.query.count()
    latest_config = ClusterConfig.query.filter_by(is_selected=True).order_by(ClusterConfig.created_at.desc()).first()

    # Distribusi cluster
    cluster_dist = {}
    if total_clustered > 0:
        for i in range(5):
            count = ClusterResult.query.filter_by(cluster_label=i).count()
            cluster_dist[CLUSTER_LABELS[i]] = count

    # Rata-rata indikator per cluster
    cluster_avg = []
    if total_clustered > 0:
        for i in range(5):
            results = db.session.query(ClusterResult, Wilayah)\
                .join(Wilayah, ClusterResult.wilayah_id == Wilayah.id)\
                .filter(ClusterResult.cluster_label == i).all()
            if results:
                avg_pou = sum(r.Wilayah.pou for r in results) / len(results)
                avg_stunting = sum(r.Wilayah.stunting for r in results) / len(results)
                avg_prod = sum(r.Wilayah.produksi_padi for r in results) / len(results)
                avg_peng = sum(r.Wilayah.pengeluaran_makanan for r in results) / len(results)
                cluster_avg.append({
                    'label': i,
                    'kategori': CLUSTER_LABELS[i],
                    'count': len(results),
                    'avg_pou': round(avg_pou, 2),
                    'avg_stunting': round(avg_stunting, 2),
                    'avg_produksi': round(avg_prod, 2),
                    'avg_pengeluaran': round(avg_peng, 2),
                    'color': CLUSTER_COLORS[i],
                })

    return render_template('dashboard.html',
        total_wilayah=total_wilayah,
        total_clustered=total_clustered,
        latest_config=latest_config,
        cluster_dist=cluster_dist,
        cluster_avg=cluster_avg,
    )

# ─────────────────────────────────────────────
# DATA WILAYAH (CRUD)
# ─────────────────────────────────────────────
@app.route('/wilayah')
def wilayah():
    data = Wilayah.query.order_by(Wilayah.id).all()
    return render_template('wilayah.html', data=data)

@app.route('/wilayah/tambah', methods=['POST'])
def tambah_wilayah():
    try:
        w = Wilayah(
            nama_kabupaten=request.form['nama_kabupaten'],
            pou=float(request.form['pou']),
            produksi_padi=float(request.form['produksi_padi']),
            stunting=float(request.form['stunting']),
            pengeluaran_makanan=float(request.form['pengeluaran_makanan']),
        )
        db.session.add(w)
        db.session.commit()
        flash('Data wilayah berhasil ditambahkan.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Gagal menambah data: {str(e)}', 'danger')
    return redirect(url_for('wilayah'))

@app.route('/wilayah/edit/<int:id>', methods=['POST'])
def edit_wilayah(id):
    w = Wilayah.query.get_or_404(id)
    try:
        w.nama_kabupaten = request.form['nama_kabupaten']
        w.pou = float(request.form['pou'])
        w.produksi_padi = float(request.form['produksi_padi'])
        w.stunting = float(request.form['stunting'])
        w.pengeluaran_makanan = float(request.form['pengeluaran_makanan'])
        db.session.commit()
        flash('Data berhasil diperbarui.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Gagal memperbarui: {str(e)}', 'danger')
    return redirect(url_for('wilayah'))

@app.route('/wilayah/hapus/<int:id>', methods=['POST'])
def hapus_wilayah(id):
    w = Wilayah.query.get_or_404(id)
    try:
        db.session.delete(w)
        db.session.commit()
        flash('Data berhasil dihapus.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Gagal menghapus: {str(e)}', 'danger')
    return redirect(url_for('wilayah'))

@app.route('/api/wilayah/<int:id>', methods=['GET'])
def get_wilayah(id):
    w = Wilayah.query.get_or_404(id)
    return jsonify(w.to_dict())

# ─────────────────────────────────────────────
# PROSES CLUSTERING
# ─────────────────────────────────────────────
@app.route('/clustering')
def clustering():
    records = [w.to_dict() for w in Wilayah.query.all()]
    elbow_data, pbw_data = get_elbow_and_eval(records)
    history = ClusterConfig.query.order_by(ClusterConfig.created_at.desc()).limit(10).all()
    return render_template('clustering.html',
        elbow_data=elbow_data,
        pbw_data=pbw_data,
        history=history,
    )

@app.route('/api/run-clustering', methods=['POST'])
def api_run_clustering():
    try:
        k = int(request.json.get('k', 5))
        if k < 2 or k > 10:
            return jsonify({'error': 'Nilai k harus antara 2–10'}), 400

        records = []
        for w in Wilayah.query.all():
            d = w.to_dict()
            d['id'] = w.id
            d['nama_kabupaten'] = w.nama_kabupaten
            records.append(d)

        result = run_kmeans(records, k=k)

        # Hapus hasil lama
        ClusterResult.query.delete()
        ClusterConfig.query.update({'is_selected': False})

        # Simpan konfigurasi
        cfg = ClusterConfig(
            k_value=k,
            silhouette_score=result['silhouette_score'],
            inertia=result['inertia'],
            is_selected=True,
        )
        db.session.add(cfg)

        # Simpan hasil per wilayah
        for r in result['results']:
            cr = ClusterResult(
                wilayah_id=r['wilayah_id'],
                cluster_label=r['cluster_label'],
                kategori=r['kategori'],
                pca_x=r['pca_x'],
                pca_y=r['pca_y'],
            )
            db.session.add(cr)

        db.session.commit()

        return jsonify({
            'success': True,
            'k': k,
            'silhouette_score': result['silhouette_score'],
            'dbi': result['dbi'],
            'chi': result['chi'],
            'inertia': result['inertia'],
            'cluster_summary': result['cluster_summary'],
            'centroids': result['centroids'],
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# ─────────────────────────────────────────────
# HASIL CLUSTERING
# ─────────────────────────────────────────────
@app.route('/hasil')
def hasil():
    rows = db.session.query(ClusterResult, Wilayah)\
        .join(Wilayah, ClusterResult.wilayah_id == Wilayah.id)\
        .order_by(ClusterResult.cluster_label, Wilayah.nama_kabupaten).all()

    latest_config = ClusterConfig.query.filter_by(is_selected=True)\
        .order_by(ClusterConfig.created_at.desc()).first()

    # PCA scatter data
    scatter_data = []
    for cr, w in rows:
        scatter_data.append({
            'x': cr.pca_x, 'y': cr.pca_y,
            'label': cr.cluster_label,
            'kategori': cr.kategori,
            'nama': w.nama_kabupaten,
            'color': CLUSTER_COLORS[cr.cluster_label],
        })

    # Summary per cluster
    cluster_summary = {}
    for cr, w in rows:
        cl = cr.cluster_label
        if cl not in cluster_summary:
            cluster_summary[cl] = {
                'label': cl,
                'kategori': CLUSTER_LABELS[cl],
                'color': CLUSTER_COLORS[cl],
                'members': [],
                'pou': [], 'stunting': [], 'produksi': [], 'pengeluaran': []
            }
        cluster_summary[cl]['members'].append(w.nama_kabupaten)
        cluster_summary[cl]['pou'].append(w.pou)
        cluster_summary[cl]['stunting'].append(w.stunting)
        cluster_summary[cl]['produksi'].append(w.produksi_padi)
        cluster_summary[cl]['pengeluaran'].append(w.pengeluaran_makanan)

    for cl in cluster_summary:
        d = cluster_summary[cl]
        n = len(d['pou'])
        d['count'] = n
        d['avg_pou'] = round(sum(d['pou']) / n, 2) if n else 0
        d['avg_stunting'] = round(sum(d['stunting']) / n, 2) if n else 0
        d['avg_produksi'] = round(sum(d['produksi']) / n, 2) if n else 0
        d['avg_pengeluaran'] = round(sum(d['pengeluaran']) / n, 2) if n else 0

    return render_template('hasil.html',
        rows=rows,
        scatter_data=scatter_data,
        cluster_summary=sorted(cluster_summary.values(), key=lambda x: x['label']),
        latest_config=latest_config,
    )

# ─────────────────────────────────────────────
# PETA
# ─────────────────────────────────────────────
@app.route('/peta')
def peta():
    rows = db.session.query(ClusterResult, Wilayah)\
        .join(Wilayah, ClusterResult.wilayah_id == Wilayah.id).all()

    map_data = []
    for cr, w in rows:
        map_data.append({
            'nama': w.nama_kabupaten,
            'cluster_label': cr.cluster_label,
            'kategori': cr.kategori,
            'color': CLUSTER_COLORS[cr.cluster_label],
            'pou': w.pou,
            'stunting': w.stunting,
            'produksi_padi': w.produksi_padi,
            'pengeluaran_makanan': w.pengeluaran_makanan,
        })

    return render_template('peta.html', map_data=map_data, cluster_colors=CLUSTER_COLORS)

# ─────────────────────────────────────────────
# API: DATA UNTUK PETA
# ─────────────────────────────────────────────
@app.route('/api/map-data')
def api_map_data():
    rows = db.session.query(ClusterResult, Wilayah)\
        .join(Wilayah, ClusterResult.wilayah_id == Wilayah.id).all()
    data = []
    for cr, w in rows:
        data.append({
            'nama': w.nama_kabupaten,
            'cluster_label': cr.cluster_label,
            'kategori': cr.kategori,
            'color': CLUSTER_COLORS[cr.cluster_label],
            'pou': w.pou,
            'stunting': w.stunting,
            'produksi_padi': w.produksi_padi,
            'pengeluaran_makanan': w.pengeluaran_makanan,
        })
    return jsonify(data)

if __name__ == '__main__':
    app.run(debug=False)