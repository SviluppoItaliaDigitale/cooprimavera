# Manuali per chi lavora in Cooprimavera

I sei manuali per i dipendenti (pulizie, verde e decoro urbano, eventi, disinfestazioni, portierato e reception, piccole manutenzioni) sono documenti **interni e riservati**: dal 12/12/2026, per scelta del presidente, stanno solo in una cartella privata di Google Drive del presidente, «Cooprimavera › Manuali per i dipendenti» (i PDF da stampare), con la sottocartella «Testi da modificare» (i testi in Markdown e l'elenco dei punti da confermare). Non stanno più in questo repository, che è pubblico.

Qui resta solo `genera.py`, che rifà i PDF dai testi.

**Per aggiornare un manuale:** scaricare da Drive il testo (`pulizie.md` ecc.) in questa cartella, correggerlo, lanciare `python3 manuali/genera.py pulizie` (o senza nome per tutti), caricare su Drive il PDF e il testo nuovi al posto dei vecchi. Testi e PDF in questa cartella non vanno mai in un commit: li ferma `.gitignore`.
