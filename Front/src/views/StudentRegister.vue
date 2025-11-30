<template>
  <div class="register-container">
    <h2>Student Registration</h2>
    <form @submit.prevent="registerStudent">
      <div class="form-group">
        <label for="name">Name:</label>
        <input type="text" id="name" v-model="student.name" required>
      </div>
      <div class="form-group">
        <label for="generation">Generation:</label>
        <input type="number" id="generation" v-model="student.generation" required>
      </div>
      <div class="form-group">
        <label for="region">Region:</label>
        <input type="text" id="region" v-model="student.region" required>
      </div>
      <div class="form-group">
        <label for="class_no">Class No:</label>
        <input type="text" id="class_no" v-model="student.class_no" required>
      </div>
      <div class="form-group">
        <label for="email">Email:</label>
        <input type="email" id="email" v-model="student.email" required>
      </div>
      <div class="form-group">
        <label for="phone">Phone:</label>
        <input type="text" id="phone" v-model="student.phone" required>
      </div>
      <div class="form-group">
        <label for="join_date">Join Date:</label>
        <input type="date" id="join_date" v-model="student.join_date" required>
      </div>
      <div class="form-group">
        <label for="expected_graduation">Expected Graduation:</label>
        <input type="date" id="expected_graduation" v-model="student.expected_graduation" required>
      </div>
      <div class="form-group">
        <label for="status">Status:</label>
        <input type="text" id="status" v-model="student.status" required>
      </div>
      <div class="form-group">
        <label for="student_number">Student Number:</label>
        <input type="text" id="student_number" v-model="student.student_number">
      </div>
      <button type="submit">Register</button>
    </form>
    <div v-if="message" class="message">{{ message }}</div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import api from '../api';

const student = ref({
  name: '',
  generation: '',
  region: '',
  class_no: '',
  email: '',
  phone: '',
  join_date: '',
  expected_graduation: '',
  status: '',
  student_number: ''
});

const message = ref('');

const registerStudent = async () => {
  try {
    const response = await api.post('/students/', student.value);
    message.value = 'Student registered successfully!';
    console.log(response.data);
    // Reset form
    student.value = {
      name: '',
      generation: '',
      region: '',
      class_no: '',
      email: '',
      phone: '',
      join_date: '',
      expected_graduation: '',
      status: '',
      student_number: ''
    };
  } catch (error) {
    console.error(error);
    message.value = 'Error registering student.';
  }
};
</script>

<style scoped>
.register-container {
  max-width: 500px;
  margin: 0 auto;
  padding: 20px;
  border: 1px solid #ccc;
  border-radius: 5px;
}
.form-group {
  margin-bottom: 15px;
}
label {
  display: block;
  margin-bottom: 5px;
}
input {
  width: 100%;
  padding: 8px;
  box-sizing: border-box;
}
button {
  padding: 10px 20px;
  background-color: #007bff;
  color: white;
  border: none;
  border-radius: 5px;
  cursor: pointer;
}
button:hover {
  background-color: #0056b3;
}
.message {
  margin-top: 20px;
  font-weight: bold;
}
</style>
