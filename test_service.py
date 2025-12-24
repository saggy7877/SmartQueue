import service

print("Service Points before assignment:")
print(service.list_service_points())

print("\nAssigning a new customer...")
assigned = service.assign_customer("TKN001")
print(f"Customer assigned to Service Point {assigned}")

print("\nService Points after assignment:")
print(service.list_service_points())
