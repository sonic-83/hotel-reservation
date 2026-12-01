from django.core.management.base import BaseCommand
from hotels.models import Hotel
from rooms.models import RoomType


DEMO_HOTELS = [
    {
        "name": "The Grand Meridian",
        "city": "Tehran",
        "address": "Valiasr Street, Tehran",
        "description": "A refined city retreat with contemporary rooms, thoughtful details, and an easy connection to the energy of the capital.",
        "image_url": "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=1200&q=85",
    },
    {
        "name": "The Garden House",
        "city": "Isfahan",
        "address": "Chaharbagh Abbasi, Isfahan",
        "description": "A calm hideaway inspired by Persian gardens, designed for slow mornings and unhurried evenings in the heart of the historic city.",
        "image_url": "https://images.unsplash.com/photo-1542314831-068cd1dbfeeb?auto=format&fit=crop&w=1200&q=85",
    },
    {
        "name": "Roya Boutique Hotel",
        "city": "Shiraz",
        "address": "Zand Boulevard, Shiraz",
        "description": "An intimate boutique stay with warm hospitality and a sense of place, moments from the poetry and gardens of Shiraz.",
        "image_url": "https://images.unsplash.com/photo-1571896349842-33c89424de2d?auto=format&fit=crop&w=1200&q=85",
    },
    {
        "name": "Araz Riverside Retreat",
        "city": "Tabriz",
        "address": "El Goli Road, Tabriz",
        "description": "A contemporary retreat with generous spaces and serene surroundings, an inviting base for discovering the character of northwest Iran.",
        "image_url": "https://images.unsplash.com/photo-1564501049412-61c2a3083791?auto=format&fit=crop&w=1200&q=85",
    },
    {
        "name": "Blue Horizon Resort",
        "city": "Kish Island",
        "address": "Marjan Beach, Kish Island",
        "description": "A sunlit island escape shaped around sea views, relaxed days, and the simple pleasure of being close to the water.",
        "image_url": "https://images.unsplash.com/photo-1582719508461-905c673771fd?auto=format&fit=crop&w=1200&q=85",
    },
    {
        "name": "Caspian Forest Lodge",
        "city": "Ramsar",
        "address": "Javaherdeh Road, Ramsar",
        "description": "A peaceful nature-led stay between forest and coast, made for fresh air, quiet moments, and a slower rhythm.",
        "image_url": "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?auto=format&fit=crop&w=1200&q=85",
    },
]


class Command(BaseCommand):
    help = "Create or update six sample Stayora properties and their room types."

    def add_arguments(self, parser):
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Delete only the six sample hotels managed by this command.",
        )

    def handle(self, *args, **options):
        if options["clear"]:
            deleted = 0
            for item in DEMO_HOTELS:
                demo_hotel = Hotel.objects.filter(name=item["name"], city=item["city"]).first()
                if demo_hotel:
                    demo_hotel.delete()
                    deleted += 1
            self.stdout.write(self.style.SUCCESS(
                f"Removed {deleted} sample hotel record(s)."
            ))
            return

        created_count = 0
        updated_count = 0
        for item in DEMO_HOTELS:
            _, created = Hotel.objects.update_or_create(
                name=item["name"],
                city=item["city"],
                defaults={
                    "address": item["address"],
                    "description": item["description"],
                    "image_url": item["image_url"],
                },
            )
            if created:
                created_count += 1
            else:
                updated_count += 1
            hotel = Hotel.objects.get(name=item["name"], city=item["city"])
            sample_rooms = [
                {"title": "Deluxe King Room", "capacity": 2, "price_per_night": "145.00", "features": "King bed\nEnsuite bathroom\nComplimentary Wi-Fi", "quantity": 8},
                {"title": "Signature Family Suite", "capacity": 4, "price_per_night": "225.00", "features": "Separate living area\nTwo sleeping zones\nBreakfast option", "quantity": 3},
            ]
            for room in sample_rooms:
                RoomType.objects.update_or_create(
                    hotel=hotel, title=room["title"],
                    defaults={key: value for key, value in room.items() if key != "title"},
                )

        self.stdout.write(self.style.SUCCESS(
            f"Sample hotels ready: {created_count} created, {updated_count} updated."
        ))
