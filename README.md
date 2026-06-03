# 🎨 Pictionary Game

[![Python](https://img.shields.io/badge/Language-Python%203.13-blue.svg)](https://www.python.org/)
[![PyQt6](https://img.shields.io/badge/UI%20Framework-PyQt6-green.svg)](https://www.riverbankcomputing.com/software/pyqt/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Un jeu de Pictionary de bureau interactif et complet développé en Python avec **PyQt6**. L'application intègre un canevas de dessin dynamique, un système de gestion de parties par manches et des outils de personnalisation de pinceaux. L'interface applique rigoureusement les heuristiques d'utilisabilité et les théories de perception visuelle pour offrir une expérience de jeu fluide et compétitive.

---

## Aperçu de l'interface

<img width="836" height="610" alt="Capture d&#39;écran 2026-06-03 143030" src="https://github.com/user-attachments/assets/17bff890-d10c-4e51-871f-9842c4c874f0" />

---

## Fonctionnalités & Composants UI

L'application exploite une architecture riche basée sur les composants natifs de PyQt6 :

* **Zone de Dessin Centrale :** Un canevas blanc maximisé pour un confort de dessin optimal, appliquant la **loi de Fitts** pour un accès rapide aux actions de tracé.
* **Panneau de Contrôle Latéral (`QDockWidget`) :** Un dock ancrable et masquable (`Ctrl + I`) qui regroupe les statuts du jeu (scores, manches) et les boutons d'action critique.
* **Configuration des Pinceaux :** Ajustement de la taille via un `QSlider` et sélection des couleurs par un menu déroulant ou via une boîte de dialogue système `QColorDialog`.
* **Système de Menus Complet (`QMenuBar`) :** Permet la gestion des fichiers (sauvegarde/chargement), la configuration avancée du pinceau (styles de ligne, gommes) et les raccourcis clavier standard (`Ctrl + Z`, `Ctrl + B`).
* **Chronomètre Dynamique (`QTimer`) :** Gestion du temps par manche avec retour visuel (le texte passe au rouge sous les 10 secondes pour créer un sentiment d'urgence).
* **Barre d'État Contextuelle (`QStatusBar`) :** Notification en temps réel des actions de jeu (mots devinés, sauts de mots) sans interrompre le flux des joueurs.
* 
---

## Choix de la disposition des éléments & du design (Principes HCI)

Le design de l'application a été pensé pour optimiser l'utilisabilité et réduire la charge cognitive:

* **Palette de Couleurs "Cozy" :** Utilisation de tons chauds marron et beige (`#8d6e63`, `#efebe9`) pour offrir un contraste suffisant tout en réduisant la fatigue visuelle lors de sessions prolongées.
* **Bords Arrondis :** Application de bordures arrondies (4-8px radius) via les feuilles de style QSS (`style.qss`) sur les boutons et cadres, les angles incurvés étant perçus comme plus conviviaux et faciles à traiter par l'esprit humain.
* **Hiérarchie Visuelle et Lecture en F :** Organisation des outils sur la gauche pour respecter les habitudes de lecture occidentales, plaçant les informations cruciales en haut et les actions en bas.
* **Mécanique Compétitive Équilibrée :** Intégration d'une pénalité de -1 point lors de l'utilisation du bouton "`Skip Word`" pour maintenir l'enjeu et empêcher le contournement des mots complexes.

---

## Architecture du Projet

Le projet est organisé ainsi :

* `PictionaryGame.py` : Script principal contenant l'initialisation de l'application et la logique de jeu.
* `style.qss` : Feuille de style globale dictant l'identité visuelle.
* `icons/` : Répertoire regroupant les icônes des menus et fonctions principales.
* `easymode.txt` / `hardmode.txt` : Banques de données contenant les listes de mots triées par difficulté.

---

## Installation et Lancement

### Prérequis
* **Python 3.11+** installé sur votre système.

### 1. Cloner le dépôt
```bash
git clone [https://github.com/Lucille865/PictionaryGame.git](https://github.com/Lucille865/PictionaryGame.git)
cd PictionaryGame
```

### 2. Installer PyQt6
```bash
pip install PyQt6
```

### 3. Lancer le jeu
```bash
python PictionaryGame.py
```

---

## Licence

Projet éducatif libre de droits, distribué sous licence MIT.
