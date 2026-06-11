from __future__ import annotations


def _company(client):
    r = client.post("/api/companies", json={"name": "PT Test", "industry": "cement"})
    assert r.status_code == 201
    return r.json()["id"]


def _product(client, company_id, **overrides):
    payload = {
        "name": "Test Cement", "category": "cement", "functional_unit": "1 tonne",
        "functional_unit_amount": 1.0, "system_boundary": "cradle_to_gate",
        "reference_year": 2024,
    }
    payload.update(overrides)
    r = client.post(f"/api/companies/{company_id}/products", json=payload)
    assert r.status_code == 201
    return r.json()["id"]


def _add_stages(client, product_id):
    stages = [
        {"stage_name": "A1_raw_materials", "material_name": "Limestone", "amount": 1350,
         "unit": "kg", "emission_factor": 0.006, "ef_source": "Ecoinvent 3.9"},
        {"stage_name": "A3_manufacturing", "material_name": "Coal", "amount": 120,
         "unit": "kg", "emission_factor": 2.424, "ef_source": "IPCC 2006"},
    ]
    for s in stages:
        r = client.post(f"/api/products/{product_id}/stages", json=s)
        assert r.status_code == 201


def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["product"] == "Tracera"


def test_seed_sample_products(client):
    # First-run seeding creates a demo company with sample products.
    companies = client.get("/api/companies").json()
    assert len(companies) >= 1
    demo = companies[-1]
    products = client.get(f"/api/companies/{demo['id']}/products").json()
    assert any(p["category"] == "cement" for p in products)


def test_create_product(client):
    company_id = _company(client)
    product_id = _product(client, company_id)
    r = client.get(f"/api/products/{product_id}")
    assert r.status_code == 200
    assert r.json()["name"] == "Test Cement"


def test_stage_co2e_autocomputed(client):
    company_id = _company(client)
    product_id = _product(client, company_id)
    r = client.post(
        f"/api/products/{product_id}/stages",
        json={"stage_name": "A1_raw_materials", "material_name": "X", "amount": 10,
              "unit": "kg", "emission_factor": 2.0, "allocation_factor": 0.5},
    )
    assert r.json()["co2e_kgco2e"] == 10 * 2.0 * 0.5


def test_calculate_lca(client):
    company_id = _company(client)
    product_id = _product(client, company_id)
    _add_stages(client, product_id)
    r = client.post(f"/api/products/{product_id}/calculate")
    assert r.status_code == 200
    body = r.json()
    assert body["total_co2e_kgco2e"] > 0
    assert body["hotspot_stage"].startswith("A3")
    assert body["data_quality_grade"] in {"A", "B", "C", "D"}
    assert "sankey" in body


def test_calculate_requires_stages(client):
    company_id = _company(client)
    product_id = _product(client, company_id)
    r = client.post(f"/api/products/{product_id}/calculate")
    assert r.status_code == 400


def test_latest_result_persisted(client):
    company_id = _company(client)
    product_id = _product(client, company_id)
    _add_stages(client, product_id)
    client.post(f"/api/products/{product_id}/calculate")
    r = client.get(f"/api/products/{product_id}/results")
    assert r.status_code == 200
    assert r.json()["data_quality_grade"] is not None


def test_sensitivity_endpoint(client):
    company_id = _company(client)
    product_id = _product(client, company_id)
    _add_stages(client, product_id)
    r = client.post(f"/api/products/{product_id}/sensitivity", json={"variation_pct": 0.1})
    assert r.status_code == 200
    assert len(r.json()["sensitivities"]) == 2


def test_cbam_endpoint(client):
    company_id = _company(client)
    product_id = _product(client, company_id)
    _add_stages(client, product_id)
    client.post(f"/api/products/{product_id}/calculate")
    r = client.post(
        f"/api/products/{product_id}/cbam",
        json={"export_volume_tonnes": 1000, "eu_carbon_price_eur": 55.0},
    )
    assert r.status_code == 200
    body = r.json()
    assert "cbam_liability_idr" in body
    assert "projection" in body


def test_cbam_benchmarks_endpoint(client):
    r = client.get("/api/cbam/benchmarks")
    assert r.status_code == 200
    assert "cement" in r.json()


def test_epd_endpoint(client):
    company_id = _company(client)
    product_id = _product(client, company_id)
    _add_stages(client, product_id)
    r = client.post(f"/api/products/{product_id}/epd")
    assert r.status_code == 200
    assert {"A1-A3", "A4", "B", "C"} == {m["module"] for m in r.json()["modules"]}


def test_epd_pdf_export(client):
    company_id = _company(client)
    product_id = _product(client, company_id)
    _add_stages(client, product_id)
    r = client.post(f"/api/products/{product_id}/epd/export")
    assert r.status_code == 200
    assert r.content[:4] == b"%PDF"


def test_scenario_endpoint(client):
    company_id = _company(client)
    product_id = _product(client, company_id)
    _add_stages(client, product_id)
    r = client.post(
        f"/api/products/{product_id}/scenarios",
        json={"reductions": {"A3_manufacturing": 50}, "target_co2e": 100},
    )
    assert r.status_code == 200
    assert r.json()["reduction_kgco2e"] > 0


def test_export_pdf(client):
    company_id = _company(client)
    product_id = _product(client, company_id)
    _add_stages(client, product_id)
    r = client.post(f"/api/products/{product_id}/export/pdf")
    assert r.status_code == 200
    assert r.content[:4] == b"%PDF"


def test_export_excel(client):
    company_id = _company(client)
    product_id = _product(client, company_id)
    _add_stages(client, product_id)
    r = client.post(f"/api/products/{product_id}/export/excel")
    assert r.status_code == 200
    # XLSX is a ZIP archive — starts with PK.
    assert r.content[:2] == b"PK"


def test_export_json(client):
    company_id = _company(client)
    product_id = _product(client, company_id)
    _add_stages(client, product_id)
    r = client.get(f"/api/products/{product_id}/export/json")
    assert r.status_code == 200
    body = r.json()
    assert body["result"]["total_co2e_kgco2e"] > 0
    assert len(body["stages"]) == 2


def test_factor_library_crud(client):
    # Seeded global factors exist.
    factors = client.get("/api/factors").json()
    assert len(factors) > 0

    created = client.post(
        "/api/factors",
        json={"name": "custom_factor", "category": "material", "factor_value": 1.5,
              "unit": "kgCO2e/kg", "region": "Indonesia", "year": 2024, "source": "internal"},
    )
    assert created.status_code == 201
    fid = created.json()["id"]

    updated = client.put(f"/api/factors/{fid}", json={"factor_value": 2.0})
    assert updated.json()["factor_value"] == 2.0

    search = client.get("/api/factors/search", params={"category": "material"})
    assert any(f["id"] == fid for f in search.json())

    assert client.delete(f"/api/factors/{fid}").status_code == 204


def test_dashboard_endpoint(client):
    company_id = _company(client)
    product_id = _product(client, company_id)
    _add_stages(client, product_id)
    client.post(f"/api/products/{product_id}/calculate")
    r = client.get(f"/api/dashboard/{company_id}")
    assert r.status_code == 200
    body = r.json()
    assert body["total_products"] == 1
    assert body["avg_footprint_kgco2e"] > 0
    assert len(body["portfolio"]) == 1


def test_update_and_delete_product(client):
    company_id = _company(client)
    product_id = _product(client, company_id)
    r = client.put(f"/api/products/{product_id}", json={"name": "Renamed"})
    assert r.json()["name"] == "Renamed"
    assert client.delete(f"/api/products/{product_id}").status_code == 204
    assert client.get(f"/api/products/{product_id}").status_code == 404


def test_product_not_found(client):
    import uuid
    r = client.get(f"/api/products/{uuid.uuid4()}")
    assert r.status_code == 404
