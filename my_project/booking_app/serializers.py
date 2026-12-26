from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from rest_framework_simplejwt.tokens import RefreshToken
from .models import (Country, UserProfile, City, Service,
                     Hotel, Hotel_image, Room, Room_image,
                     Booking, Review)


class UserRegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ('username', 'email', 'password', 'first_name', 'last_name',
                  'age', 'phone_number', 'role')
        extra_kwargs = {'password': {'write_only': True, 'validators': [validate_password]}}

    def create(self, validated_data):
        user = UserProfile.objects.create_user(**validated_data)
        return user

    def to_representation(self, instance):
        refresh = RefreshToken.for_user(instance)
        return {
            'user': {
                'username': instance.username,
                'email': instance.email,
            },
            'access': str(refresh.access_token),
            'refresh': str(refresh),
        }


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        user = authenticate(**data)
        if user and user.is_active:
            return user
        raise serializers.ValidationError("Неверные учетные данные")

    def to_representation(self, instance):
        refresh = RefreshToken.for_user(instance)
        return {
            'user': {
                'username': instance.username,
                'email': instance.email,
            },
            'access': str(refresh.access_token),
            'refresh': str(refresh),
        }


def check_hotel_owner(serializer, hotel):
    if hotel.owner != serializer.context['request'].user:
        raise serializers.ValidationError('Это не ваш отель')
    return hotel


class CountrySerializer(serializers.ModelSerializer):
    class Meta:
        model = Country
        fields = '__all__'


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'age',
                  'phone_number', 'user_image', 'country', 'role', 'date_registered']
        read_only_fields = ['username', 'role']


class UserProfileNameSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['first_name', 'last_name']


class CityListSerializer(serializers.ModelSerializer):
    class Meta:
        model = City
        fields = ['id', 'city_name', 'city_image']


class Hotel_imageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hotel_image
        fields = ['id', 'hotel', 'hotel_image']

    def validate_hotel(self, hotel):
        return check_hotel_owner(self, hotel)


class HotelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hotel
        fields = ['id', 'hotel_name', 'city', 'country', 'hotel_star', 'street',
                  'link_map', 'postal_index', 'service', 'description', 'owner']
        read_only_fields = ['owner']

    def validate(self, data):
        city = data.get('city') or self.instance.city
        country = data.get('country') or self.instance.country
        if city.country != country:
            raise serializers.ValidationError('Город не относится к выбранной стране')
        return data


class HotelListSerializer(serializers.ModelSerializer):
    hotel_image = Hotel_imageSerializer(read_only=True, many=True)
    avg_rating = serializers.SerializerMethodField()
    count_review = serializers.SerializerMethodField()

    class Meta:
        model = Hotel
        fields = ['id', 'hotel_name', 'hotel_image', 'avg_rating', 'count_review']

    def get_avg_rating(self, obj):
        return obj.get_avg_rating()

    def get_count_review(self, obj):
        return obj.get_count_review()


class CityDetailSerializer(serializers.ModelSerializer):
    city_hotel = HotelListSerializer(many=True)

    class Meta:
        model = City
        fields = ['city_name', 'city_image', 'city_hotel']


class ServiceNameSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = ['service_name', 'service_image']


class ServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = '__all__'


class RoomListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Room
        fields = ['id', 'room_type', 'hotel_number',
                  'room_status', 'price', 'max_guest', 'room_description']


class RoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Room
        fields = ['id', 'hotel', 'hotel_number', 'room_type', 'room_status',
                  'price', 'room_description', 'max_guest']

    def validate_hotel(self, hotel):
        return check_hotel_owner(self, hotel)


class Room_imageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Room_image
        fields = ['id', 'room', 'room_image']

    def validate_room(self, room):
        check_hotel_owner(self, room.hotel)
        return room


class RoomDetailSerializer(serializers.ModelSerializer):
    room_image = Room_imageSerializer(read_only=True, many=True)

    class Meta:
        model = Room
        fields = ['hotel', 'room_type', 'hotel_number', 'room_status', 'price',
                  'max_guest', 'room_description', 'room_image']


class ReviewListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ['id', 'user', 'text', 'rating']


class ReviewDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ['user', 'text', 'rating', 'created_date']


class ReviewCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ['id', 'hotel', 'user', 'text', 'rating', 'created_date']
        read_only_fields = ['user']


class HotelDetailSerializer(serializers.ModelSerializer):
    city = CityListSerializer()
    country = CountrySerializer()
    hotel_image = Hotel_imageSerializer(read_only=True, many=True)
    service = ServiceNameSerializer(many=True)
    owner = UserProfileNameSerializer()
    hotel_room = RoomListSerializer(many=True)
    hotel_review = ReviewListSerializer(many=True)
    avg_rating = serializers.SerializerMethodField()
    count_review = serializers.SerializerMethodField()

    class Meta:
        model = Hotel
        fields = ['hotel_name', 'city', 'country', 'hotel_star', 'street',
                  'link_map', 'postal_index', 'service', 'description',
                  'owner', 'hotel_image', 'hotel_room', 'hotel_review', 'avg_rating', 'count_review']

    def get_avg_rating(self, obj):
        return obj.get_avg_rating()

    def get_count_review(self, obj):
        return obj.get_count_review()


class BookingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = ['id', 'hotel', 'room', 'user', 'check_in', 'check_out', 'created_date']
        read_only_fields = ['user']

    def validate(self, data):
        def value(name):
            return data[name] if name in data else getattr(self.instance, name)

        if value('check_in') >= value('check_out'):
            raise serializers.ValidationError('Дата выезда должна быть позже даты заезда')
        if value('room').hotel != value('hotel'):
            raise serializers.ValidationError('Этот номер находится в другом отеле')
        bookings = Booking.objects.filter(room=value('room'),
                                          check_in__lt=value('check_out'),
                                          check_out__gt=value('check_in'))
        if self.instance:
            bookings = bookings.exclude(pk=self.instance.pk)
        if bookings.exists():
            raise serializers.ValidationError('Номер уже забронирован на эти даты')
        return data
