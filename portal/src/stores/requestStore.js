import { defineStore } from 'pinia'
import { requestService } from '../services/requestService'

export const useRequestStore = defineStore('request', {
  state: () => ({
    requestList: [],
    selectedRequest: null,
    totalPages: 1,
    currentPage: 1,
    perPage: 25,
    loading: false,
    error: null
  }),

  actions: {
    async fetchRequests(filters = {}) {
      this.loading = true
      this.error = null

      try {
        const params = {
          page: this.currentPage,
          per_page: this.perPage,
          ...filters
        }

        const data = await requestService.getRequests(params)

        this.requestList = data.items || []
        this.totalPages = data.pages || 1
        this.currentPage = data.page || 1
        this.perPage = data.per_page || 25

        return data
      } catch (err) {
        this.error =
          err.response?.data?.error ||
          'Error al cargar los pedidos'

        throw err
      } finally {
        this.loading = false
      }
    },

    async fetchRequest(id) {
      this.loading = true
      this.error = null
      this.selectedRequest = null

      try {
        const data = await requestService.getRequest(id)
        this.selectedRequest = data
        return data
      } catch (err) {
        this.error =
          err.response?.data?.error ||
          'Error al cargar el pedido'

        throw err
      } finally {
        this.loading = false
      }
    },

    async createRequest(data) {
      this.loading = true
      this.error = null

      try {
        const createdRequests = await requestService.createRequest(data)
        return createdRequests
      } catch (err) {
        this.error =
          err.response?.data?.error ||
          'Error al crear el pedido'

        throw err
      } finally {
        this.loading = false
      }
    },

    async updateRequest(id, data) {
      this.loading = true
      this.error = null

      try {
        const updatedRequest = await requestService.updateRequest(id, data)
        return updatedRequest
      } catch (err) {
        this.error =
          err.response?.data?.error ||
          'Error al actualizar el pedido'

        throw err
      } finally {
        this.loading = false
      }
    },
    async deleteRequest(id) {
      this.loading = true
      this.error = null
      
      try {
        await requestService.deleteRequest(id)
      } catch (err) {
        this.error =
          err.response?.data?.error ||
          'Error al eliminar el pedido'

        throw err
      } finally {
        this.loading = false
      }
    },
    setPage(page) {
      if (page >= 1 && page <= this.totalPages) {
        this.currentPage = page
      }
    }
  }
}) 