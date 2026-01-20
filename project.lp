% =============================================
% 1. DATI CITTA' (Costanti del problema)
% =============================================
poi(colosseo). poi(auditorium).

% Hotel: ID, Costo/Notte, Capacità Max
hotel(h_centro, 120, 10).      % Centrale, costoso, piccolo
hotel(h_stazione, 70, 50).     % Medio
hotel(h_periferia, 40, 100).   % Economico, grande, lontano

% Distanze (Hotel -> POI in metri)
dist(h_centro, colosseo, 500).    dist(h_centro, auditorium, 4000).
dist(h_stazione, colosseo, 2000). dist(h_stazione, auditorium, 3000).
dist(h_periferia, colosseo, 8000). dist(h_periferia, auditorium, 9000).

% =============================================
% 2. GENERAZIONE
% =============================================
% Ogni persona deve alloggiare in esattamente un hotel.
% I fatti persona(...) vengono forniti in input da file esterni o script.
{ alloggia(P, H) : hotel(H, _, _) } = 1 :- persona(P, _, _, _, _).

% =============================================
% 3. LOGICA DI BUSINESS
% =============================================

% (A) Giorni in cui la persona occupa una stanza
occupa_giorno(P, G) :- persona(P, _, _, Start, Dur), G = Start..Start+Dur-1.

% (B) Cammino giornaliero per un dato Hotel (Andata/Ritorno x 2 POI)
% Calcoliamo i metri totali e convertiamo in km per leggibilità.
km_giornalieri(H, Km) :- 
    hotel(H, _, _),
    Metri = #sum { D*2 : dist(H, POI, D), poi(POI) },
    Km = Metri / 1000.

% (C) Costo totale del soggiorno
costo_totale(P, H, C) :-
    persona(P, _, _, _, Dur),
    hotel(H, Prezzo, _),
    C = Prezzo * Dur.

% =============================================
% 4. VINCOLI (HARD CONSTRAINTS)
% =============================================

% 1. Vincolo Budget: Il costo non può superare il budget della persona.
:- alloggia(P, H), costo_totale(P, H, C), persona(P, Budget, _, _, _), C > Budget.

% 2. Vincolo Fisico: I km non possono superare la resistenza della persona.
:- alloggia(P, H), km_giornalieri(H, Km), persona(P, _, MaxKm, _, _), Km > MaxKm.

% 3. Vincolo Capacità: Le persone presenti nel giorno G non devono superare la capienza.
:- hotel(H, _, Cap), occupa_giorno(_, G),
   #count { P : alloggia(P, H), occupa_giorno(P, G) } > Cap.

% =============================================
% 5. OTTIMIZZAZIONE DINAMICA
% =============================================
% Costante mode controllabile da riga di comando.
% mode=1 -> Minimizza KM (Priorità al comfort)
% mode=2 -> Minimizza COSTI (Priorità al budget)
#const mode=1.

#minimize { Km*Dur@1 : alloggia(P, H), km_giornalieri(H, Km), persona(P, _, _, _, Dur), mode=1 }.
#minimize { C@1      : alloggia(P, H), costo_totale(P, H, C), mode=2 }.

% =============================================
% 6. OUTPUT
% =============================================
#show alloggia/2.
#show stat_costo_totale(C) : C = #sum { Costo,P : alloggia(P,H), costo_totale(P,H,Costo) }.
#show stat_km_totali(K)    : K = #sum { Km*Dur,P : alloggia(P,H), km_giornalieri(H,Km), persona(P,_,_,_,Dur) }.