// Car Price Predictor - Application Logic (Clean & Fast)

document.addEventListener('DOMContentLoaded', () => {
    let datasetCurrentPage = 1;
    const datasetPageSize = 10;

    // ----------------------------------------------------------------
    // Navigation Tabs (Calculator vs 10,000 Dataset)
    // ----------------------------------------------------------------
    const tabCalcBtn = document.getElementById('tab-calculator-btn');
    const tabDataBtn = document.getElementById('tab-database-btn');
    const viewCalc = document.getElementById('view-calculator');
    const viewData = document.getElementById('view-database');
    const switchToDataBtn = document.getElementById('switch-to-data-btn');

    function showCalculatorTab() {
        tabCalcBtn.classList.add('bg-blue-600', 'text-white');
        tabCalcBtn.classList.remove('bg-slate-700/60', 'text-slate-300');
        tabDataBtn.classList.remove('bg-blue-600', 'text-white');
        tabDataBtn.classList.add('bg-slate-700/60', 'text-slate-300');

        viewCalc.classList.remove('hidden');
        viewData.classList.add('hidden');
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }

    function showDatabaseTab() {
        tabDataBtn.classList.add('bg-blue-600', 'text-white');
        tabDataBtn.classList.remove('bg-slate-700/60', 'text-slate-300');
        tabCalcBtn.classList.remove('bg-blue-600', 'text-white');
        tabCalcBtn.classList.add('bg-slate-700/60', 'text-slate-300');

        viewData.classList.remove('hidden');
        viewCalc.classList.add('hidden');
        loadDatasetTable();
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }

    tabCalcBtn.addEventListener('click', showCalculatorTab);
    tabDataBtn.addEventListener('click', showDatabaseTab);
    if (switchToDataBtn) {
        switchToDataBtn.addEventListener('click', showDatabaseTab);
    }

    // ----------------------------------------------------------------
    // Brand & Model Selection
    // ----------------------------------------------------------------
    const brandPills = document.querySelectorAll('.brand-pill');
    const brandInput = document.getElementById('brand');
    const modelSelect = document.getElementById('model');

    brandPills.forEach(pill => {
        pill.addEventListener('click', () => {
            brandPills.forEach(p => {
                p.classList.remove('active-brand');
                p.classList.add('bg-slate-800/80', 'border-slate-700', 'text-slate-300');
            });
            pill.classList.add('active-brand');
            pill.classList.remove('bg-slate-800/80', 'border-slate-700', 'text-slate-300');

            const chosenBrand = pill.getAttribute('data-brand');
            brandInput.value = chosenBrand;

            // Fetch models for chosen brand
            fetch(`/api/models/${encodeURIComponent(chosenBrand)}`)
                .then(res => res.json())
                .then(res => {
                    if (res.success) {
                        modelSelect.innerHTML = '';
                        let first = true;
                        for (const mName in res.models) {
                            const opt = document.createElement('option');
                            opt.value = mName;
                            opt.textContent = mName;
                            if (first) {
                                opt.selected = true;
                                first = false;
                            }
                            modelSelect.appendChild(opt);
                        }
                        updateSpecsFromCatalog(chosenBrand, modelSelect.value);
                        triggerPrediction();
                    }
                });
        });
    });

    modelSelect.addEventListener('change', () => {
        updateSpecsFromCatalog(brandInput.value, modelSelect.value);
        triggerPrediction();
    });

    function updateSpecsFromCatalog(brand, modelName) {
        fetch(`/api/models/${encodeURIComponent(brand)}`)
            .then(res => res.json())
            .then(res => {
                if (res.success && res.models[modelName]) {
                    const info = res.models[modelName];
                    if (info.cc !== undefined) document.getElementById('engine_cc').value = info.cc;
                    if (info.bhp !== undefined) document.getElementById('max_power_bhp').value = info.bhp;
                    if (info.kmpl !== undefined) document.getElementById('mileage_kmpl').value = info.kmpl;
                    if (info.seats !== undefined) document.getElementById('seats').value = info.seats;
                    
                    if (info.fuel && info.fuel.length > 0) {
                        const currentFuel = document.getElementById('fuel_type').value;
                        if (!info.fuel.includes(currentFuel)) {
                            selectFuel(info.fuel[0]);
                        }
                    }
                }
            });
    }

    // ----------------------------------------------------------------
    // Sliders & Selection Controls
    // ----------------------------------------------------------------
    const yearSlider = document.getElementById('year');
    const yearDisplay = document.getElementById('year-display');
    yearSlider.addEventListener('input', () => {
        const val = parseInt(yearSlider.value);
        const age = 2026 - val;
        yearDisplay.textContent = `${val} (${age} Years Old)`;
    });
    yearSlider.addEventListener('change', triggerPrediction);

    const kmSlider = document.getElementById('km_driven');
    const kmDisplay = document.getElementById('km-display');
    kmSlider.addEventListener('input', () => {
        kmDisplay.textContent = `${parseInt(kmSlider.value).toLocaleString()} km`;
    });
    kmSlider.addEventListener('change', triggerPrediction);

    document.querySelectorAll('.km-preset').forEach(btn => {
        btn.addEventListener('click', () => {
            const km = btn.getAttribute('data-km');
            kmSlider.value = km;
            kmDisplay.textContent = `${parseInt(km).toLocaleString()} km`;
            triggerPrediction();
        });
    });

    // Fuel Type
    const fuelBtns = document.querySelectorAll('.fuel-btn');
    const fuelInput = document.getElementById('fuel_type');
    function selectFuel(fuel) {
        fuelBtns.forEach(b => {
            b.classList.remove('active-pill');
            b.classList.add('bg-slate-800/80', 'border-slate-700', 'text-slate-300');
            if (b.getAttribute('data-fuel') === fuel) {
                b.classList.add('active-pill');
                b.classList.remove('bg-slate-800/80', 'border-slate-700', 'text-slate-300');
            }
        });
        fuelInput.value = fuel;
    }
    fuelBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            selectFuel(btn.getAttribute('data-fuel'));
            triggerPrediction();
        });
    });

    // Transmission
    const transBtns = document.querySelectorAll('.trans-btn');
    const transInput = document.getElementById('transmission');
    transBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            transBtns.forEach(b => {
                b.classList.remove('active-pill');
                b.classList.add('bg-slate-800/80', 'border-slate-700', 'text-slate-300');
            });
            btn.classList.add('active-pill');
            btn.classList.remove('bg-slate-800/80', 'border-slate-700', 'text-slate-300');
            transInput.value = btn.getAttribute('data-trans');
            triggerPrediction();
        });
    });

    // Ownership
    const ownerBtns = document.querySelectorAll('.owner-btn');
    const ownerInput = document.getElementById('owner');
    ownerBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            ownerBtns.forEach(b => {
                b.classList.remove('active-pill');
                b.classList.add('bg-slate-800/80', 'border-slate-700', 'text-slate-300');
            });
            btn.classList.add('active-pill');
            btn.classList.remove('bg-slate-800/80', 'border-slate-700', 'text-slate-300');
            ownerInput.value = btn.getAttribute('data-owner');
            triggerPrediction();
        });
    });

    // Prediction Form Submit
    document.getElementById('prediction-form').addEventListener('submit', (e) => {
        e.preventDefault();
        triggerPrediction();
    });

    // ----------------------------------------------------------------
    // Prediction API Call
    // ----------------------------------------------------------------
    function triggerPrediction() {
        const payload = {
            brand: brandInput.value,
            model: modelSelect.value,
            year: parseInt(yearSlider.value),
            fuel_type: fuelInput.value,
            transmission: transInput.value,
            owner: ownerInput.value,
            km_driven: parseFloat(kmSlider.value),
            mileage_kmpl: parseFloat(document.getElementById('mileage_kmpl').value) || 18.0,
            engine_cc: parseFloat(document.getElementById('engine_cc').value) || 1497,
            max_power_bhp: parseFloat(document.getElementById('max_power_bhp').value) || 115,
            seats: parseInt(document.getElementById('seats').value) || 5
        };

        const calcBtn = document.getElementById('calculate-btn');
        const origText = calcBtn.innerHTML;
        calcBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Calculating...';

        fetch('/predict', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        })
        .then(res => res.json())
        .then(data => {
            calcBtn.innerHTML = origText;
            if (data.success) {
                const pred = data.prediction;
                document.getElementById('price-lakhs').innerHTML = `₹ ${pred.price_lakhs.toFixed(2)} <span class="text-xl text-slate-300 font-normal">Lakhs</span>`;
                document.getElementById('price-inr').textContent = `₹ ${pred.price_inr} INR`;
                document.getElementById('low-bound').textContent = `₹ ${pred.low_bound_lakhs} L`;
                document.getElementById('fair-bound').textContent = `₹ ${pred.price_lakhs} L`;
                document.getElementById('high-bound').textContent = `₹ ${pred.high_bound_lakhs} L`;

                document.getElementById('summary-car-name').textContent = `${payload.brand} ${payload.model} (${payload.year})`;
                document.getElementById('summary-emi').textContent = `₹ ${pred.default_emi} / mo`;
                document.getElementById('summary-category').textContent = `${payload.fuel_type} • ${payload.transmission}`;
            }
        })
        .catch(err => {
            calcBtn.innerHTML = origText;
            console.error(err);
        });
    }

    // ----------------------------------------------------------------
    // 10,000 Dataset Table Logic
    // ----------------------------------------------------------------
    const datasetSearch = document.getElementById('dataset-search');
    const datasetBrandFilter = document.getElementById('dataset-brand-filter');
    const datasetFuelFilter = document.getElementById('dataset-fuel-filter');
    const tableBody = document.getElementById('dataset-table-body');
    const prevPageBtn = document.getElementById('prev-page-btn');
    const nextPageBtn = document.getElementById('next-page-btn');
    const currentPageNum = document.getElementById('current-page-num');
    const totalPageNum = document.getElementById('total-page-num');
    const totalCountEl = document.getElementById('dataset-total-count');

    function loadDatasetTable() {
        const search = datasetSearch ? datasetSearch.value.trim() : '';
        const brand = datasetBrandFilter ? datasetBrandFilter.value : 'All';
        const fuel = datasetFuelFilter ? datasetFuelFilter.value : 'All';

        const url = `/api/dataset?page=${datasetCurrentPage}&page_size=${datasetPageSize}&search=${encodeURIComponent(search)}&brand=${encodeURIComponent(brand)}&fuel=${encodeURIComponent(fuel)}`;

        fetch(url)
            .then(res => res.json())
            .then(res => {
                if (res.success) {
                    tableBody.innerHTML = '';
                    totalCountEl.textContent = res.total_records.toLocaleString();
                    currentPageNum.textContent = res.page;
                    totalPageNum.textContent = res.total_pages;

                    prevPageBtn.disabled = res.page <= 1;
                    nextPageBtn.disabled = res.page >= res.total_pages;

                    if (res.cars.length === 0) {
                        tableBody.innerHTML = `<tr><td colspan="8" class="text-center py-6 text-slate-400">No cars found.</td></tr>`;
                        return;
                    }

                    res.cars.forEach(car => {
                        const tr = document.createElement('tr');
                        tr.className = 'hover:bg-slate-800 transition cursor-pointer';
                        tr.title = 'Click to calculate price for this car';
                        
                        tr.addEventListener('click', () => {
                            loadCarIntoForm(car);
                        });

                        tr.innerHTML = `
                            <td class="p-3 font-semibold text-white">${car.brand} ${car.model}</td>
                            <td class="p-3 text-slate-300">${car.year}</td>
                            <td class="p-3"><span class="px-2 py-0.5 rounded text-[11px] bg-slate-800 text-slate-200 border border-slate-700">${car.fuel_type}</span></td>
                            <td class="p-3 text-slate-300">${car.transmission}</td>
                            <td class="p-3 font-mono text-slate-300">${car.km_driven.toLocaleString()} km</td>
                            <td class="p-3 text-slate-300">${car.max_power_bhp} bhp</td>
                            <td class="p-3 text-slate-400">${car.owner}</td>
                            <td class="p-3 text-right font-mono font-bold text-blue-400">₹ ${car.selling_price.toFixed(2)} L</td>
                        `;
                        tableBody.appendChild(tr);
                    });
                }
            });
    }

    function loadCarIntoForm(car) {
        showCalculatorTab();

        const pill = Array.from(brandPills).find(p => p.getAttribute('data-brand') === car.brand);
        if (pill) pill.click();

        setTimeout(() => {
            modelSelect.value = car.model;
            yearSlider.value = car.year;
            yearDisplay.textContent = `${car.year} (${2026 - car.year} Years Old)`;
            kmSlider.value = car.km_driven;
            kmDisplay.textContent = `${car.km_driven.toLocaleString()} km`;
            
            selectFuel(car.fuel_type);

            const transBtn = Array.from(transBtns).find(b => b.getAttribute('data-trans') === car.transmission);
            if (transBtn) transBtn.click();

            const ownerBtn = Array.from(ownerBtns).find(b => b.getAttribute('data-owner') === car.owner);
            if (ownerBtn) ownerBtn.click();

            document.getElementById('engine_cc').value = car.engine_cc;
            document.getElementById('max_power_bhp').value = car.max_power_bhp;
            document.getElementById('mileage_kmpl').value = car.mileage_kmpl;
            document.getElementById('seats').value = car.seats;

            triggerPrediction();
        }, 150);
    }

    if (datasetSearch) {
        let t = null;
        datasetSearch.addEventListener('input', () => {
            clearTimeout(t);
            t = setTimeout(() => {
                datasetCurrentPage = 1;
                loadDatasetTable();
            }, 300);
        });
    }

    if (datasetBrandFilter) {
        datasetBrandFilter.addEventListener('change', () => {
            datasetCurrentPage = 1;
            loadDatasetTable();
        });
    }

    if (datasetFuelFilter) {
        datasetFuelFilter.addEventListener('change', () => {
            datasetCurrentPage = 1;
            loadDatasetTable();
        });
    }

    if (prevPageBtn) {
        prevPageBtn.addEventListener('click', () => {
            if (datasetCurrentPage > 1) {
                datasetCurrentPage--;
                loadDatasetTable();
            }
        });
    }

    if (nextPageBtn) {
        nextPageBtn.addEventListener('click', () => {
            datasetCurrentPage++;
            loadDatasetTable();
        });
    }

    // Initial Prediction
    triggerPrediction();
});
