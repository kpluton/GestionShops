#!/bin/bash

VENV_PATH="/home/patrice/PROJECTS/VENVs/venv"
# clear

pwd

echo "🚀 Lancement des tests..."

# Script pour lancer les tests
echo "🔄 Nettoyage des fichiers de cache Python..."
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
find . -type f -name "*.pyc" -delete 2>/dev/null || true
find . -type f -name "*.pyo" -delete 2>/dev/null || true
rm -rf test_media
echo "✅ Nettoyage terminé!"


# Renommer les fichiers des dossiers du répertoire 'apps/
echo "🔄 Renommage des fichiers de test pour éviter les conflits..."
for app_path in apps/*; do
  # On vérifie que c'est bien un répertoire avant de continuer
  if [ -d "" ]; then
      # On extrait le nom de l'application à partir du chemin complet
      app=

      # On vérifie que le répertoire de tests existe
      if [ -d "/tests" ]; then
          echo "Traitement de ..."

          # Utilisation d'une boucle pour éviter la répétition
          for test_type in models serializers views permissions roles; do
              source_file="apps//tests/test_.py"

              # Correction de l'erreur ici pour le nom de fichier de destination
              dest_file="apps//tests/test__.py"

              if [ -f "" ]; then
                  mv "" ""
                  echo "  ✅ Renommé  en "
              fi
          done
      fi
  fi
done
echo "✅ Renommage terminé!"

# Activer l'environnement virtuel
echo "🔄 Activation de l'environnement virtuel depuis /home/patrice/PROJECTS/VENVs/venv..."
source "/home/patrice/PROJECTS/VENVs/venv/bin/activate"

# Exporter la variable d'environnement
export DJANGO_SETTINGS_MODULE=config.settings.test

echo ""
echo ""
# Lancer les tests avec Pytest
python -m pytest -v
echo ""
echo ""

echo "🧹 Nettoyage des fichiers de cache Python..."
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
find . -type f -name "*.pyc" -delete 2>/dev/null || true
find . -type f -name "*.pyo" -delete 2>/dev/null || true

rm -rf test_media
echo "✅ Tests terminés!"
echo ""
echo ""
