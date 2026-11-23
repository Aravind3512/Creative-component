# SafeRev public read-only runtime

Run `python -m pip install -r requirements.txt`, then `streamlit run app.py`.
Configure SAFEREV_PUBLIC_SUPABASE_URL and SAFEREV_PUBLIC_SUPABASE_KEY through
host environment settings. The public app refuses operator/service-role keys.
Default mode is live; no observations or results are bundled. Preview data needs
an explicitly supplied local projection and SAFEREV_PUBLIC_MODE=preview.
This export has not been deployed or qualified on the target Linux host.
Source package/entrypoint only; no datasets, queue, raw attempts or credentials.
The retained research_model.py supplies a strict JSON helper; public UI never
instantiates its model client. Operational worker/publisher/store are excluded.
