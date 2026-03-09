#!/bin/bash
echo "============================================"
echo "WoW Guild Manager - Setup Script"
echo "============================================"
echo ""

echo "[1/4] Installing required packages..."
pip install django django-filter matplotlib pillow
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install packages."
    exit 1
fi

echo ""
echo "[2/4] Running database migrations..."
python manage.py migrate
if [ $? -ne 0 ]; then
    echo "ERROR: Migration failed."
    exit 1
fi

echo ""
echo "[3/4] Creating superuser (optional - press Ctrl+C to skip)..."
python manage.py createsuperuser

echo ""
echo "[4/4] Setup complete!"
echo ""
echo "To run the development server:"
echo "  python manage.py runserver"
echo ""
echo "To run tests:"
echo "  python manage.py test wowapp"
