from django.test import TestCase
from ..Services import ProfileService , EmailAlreadyExistsError


class ProfileServiceTest(TestCase):
    def setUp(self):
        self.email = 'testing@gmail'
        self.password= '12345645'
        self.first_name='tester'
        self.last_name='system'
        self.phone_number= '1234567'

    def test_seccessful_user_creation(self):

        new_user = ProfileService.register_new_user(self.email, self.password, self.first_name, self.last_name, self.phone_number)    

        self.assertEqual(new_user.first_name, self.first_name)
        self.assertEqual(new_user.member_profile.phone_number, self.phone_number)

    def test_integrity_error(self):

        new_user = ProfileService.register_new_user(self.email, self.password, self.first_name,self.last_name, self.phone_number) 

        with self.assertRaises(EmailAlreadyExistsError):
            ProfileService.register_new_user(self.email, self.password, self.first_name,self.last_name, self.phone_number)

    def test_successful_profile_update(self):
         
        last_name= 'abdi adde'
        phone = '129999'

        new_user = ProfileService.register_new_user(self.email, self.password, self.first_name,self.last_name, self.phone_number) 

        updated_user = ProfileService.update_user_profile(new_user,{'last_name': last_name, 'phone_number': phone} )
        self.assertEqual(updated_user.last_name, last_name)
        self.assertEqual(updated_user.member_profile.phone_number, phone)